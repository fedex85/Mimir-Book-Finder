"""API del Buscador de Libros (FastAPI).

La búsqueda combina la selección local (books.json) con Open Library en vivo.
No hay base de datos: solo una caché en memoria de las sinopsis ya generadas.
"""
import logging
import os
import threading
from functools import lru_cache

from fastapi import FastAPI, HTTPException, Query
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.models import Book, BookDetail, RecommendRequest, SearchRequest, SearchResponse, Sinopsis
from app.services import ai_service, book_service, openlibrary

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("buscador")

app = FastAPI(title="Buscador de Libros")

# Permite peticiones desde el frontend de Vite en desarrollo
# Orígenes permitidos: en local, Vite. Al publicar, se añaden con ALLOWED_ORIGINS (separados por comas).
ORIGENES = ["http://localhost:5173", "http://127.0.0.1:5173"] + [
    o.strip() for o in os.getenv("ALLOWED_ORIGINS", "").split(",") if o.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=ORIGENES,
    allow_methods=["*"],
    allow_headers=["*"],
)

MAX_RESULTADOS = 36
TEXTOS = {
    "es": {
        "fallback_ia": "La IA no está disponible ahora mismo; te muestro resultados de la selección.",
        "sin_internet": "No se pudo consultar Open Library; te muestro resultados de la selección.",
        "nada": "No encontré libros para esa búsqueda. Prueba con otras palabras.",
        "recomendaciones": "Estas son mis recomendaciones.",
    },
    "en": {
        "fallback_ia": "The AI isn't available right now; showing results from the selection.",
        "sin_internet": "Couldn't reach Open Library; showing results from the selection.",
        "nada": "No books found for that search. Try other words.",
        "recomendaciones": "Here are my recommendations.",
    },
}


@app.exception_handler(RequestValidationError)
async def validation_handler(request, exc: RequestValidationError):
    """Mensajes claros en español (el código sigue siendo 422)."""
    return JSONResponse(
        status_code=422,
        content={"detail": "Petición no válida: la consulta no puede estar vacía y debe tener menos de 300 caracteres."},
    )


def _unir(*listas: list[dict]) -> list[dict]:
    """Une listas quitando el mismo libro repetido (mismo título y autor)."""
    vistos, resultado = set(), []
    for lista in listas:
        for libro in lista:
            clave = (book_service.normalize(libro["titulo"]), book_service.normalize(libro["autor"].split(",")[0]))
            if clave not in vistos:
                vistos.add(clave)
                resultado.append(libro)
    return resultado[:MAX_RESULTADOS]


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/books", response_model=list[Book])
def list_books(
    q: str | None = Query(None, max_length=299),
    genero: str | None = Query(None, max_length=100),
    autor: str | None = Query(None, max_length=100),
):
    """Selección local (books.json), usada para las estanterías de la portada."""
    return book_service.filter_books(q=q, genero=genero, autor=autor)


LARGO_ORIGINAL = 700  # la descripción original se muestra recortada mientras llega el resumen


@lru_cache(maxsize=512)
def _descripcion(libro_id: str) -> tuple[str, str | None]:
    """Texto real del libro (sin IA) y su fuente. Solo red: Open Library y, si hace falta, Google Books."""
    if libro_id.isdigit():
        libro = book_service.get_book(int(libro_id))
        return (libro["sinopsis"], "seleccion") if libro else ("", None)
    obra = openlibrary.obra(libro_id)
    if len(obra["descripcion"]) >= 80:
        return obra["descripcion"], "openlibrary"
    try:
        texto = openlibrary.descripcion_google(obra["titulo"], obra["autor"], "es")
    except Exception:  # noqa: BLE001
        logger.exception("Fallo al consultar Google Books")
        texto = ""
    return (texto, "google") if texto else ("", None)


# Resúmenes ya hechos por la IA, en memoria (se pierden al reiniciar; no es una base de datos)
_resumenes: dict[tuple[str, str], str] = {}
_resumenes_lock = threading.Lock()


def _ya_resumida(libro_id: str, lang: str, texto: str) -> bool:
    """Una sinopsis no necesita IA si no hay texto o si es de la selección y ya está en español."""
    return not texto or (libro_id.isdigit() and lang == "es")


def _recortar(texto: str) -> str:
    return texto if len(texto) <= LARGO_ORIGINAL else texto[:LARGO_ORIGINAL].rsplit(" ", 1)[0] + "…"


def _resumir(libro_id: str, lang: str) -> tuple[str, str | None]:
    """Resumen (o traducción) con IA, guardado en memoria. Si la IA falla, la descripción recortada."""
    texto, fuente = _descripcion(libro_id)
    if _ya_resumida(libro_id, lang, texto):
        return texto, fuente
    with _resumenes_lock:
        if (libro_id, lang) in _resumenes:
            return _resumenes[(libro_id, lang)], fuente
    try:
        if libro_id.isdigit():
            resultado = ai_service.traducir(texto, lang)
        else:
            resultado = ai_service.resumir_sinopsis(texto, openlibrary.obra(libro_id)["titulo"], lang)
    except Exception:  # noqa: BLE001 - sin IA se queda la descripción original (no se guarda: se reintenta)
        logger.exception("No se pudo resumir la sinopsis")
        return _recortar(texto), fuente
    if not resultado:
        return _recortar(texto), fuente
    with _resumenes_lock:
        if len(_resumenes) > 1000:
            _resumenes.clear()
        _resumenes[(libro_id, lang)] = resultado
    return resultado, fuente


def _validar_id(book_id: str) -> None:
    if book_id.isdigit():
        if book_service.get_book(int(book_id)) is None:
            raise HTTPException(status_code=404, detail="Libro no encontrado.")
    elif not book_id.startswith("OL") or not book_id.endswith("W") or len(book_id) > 20:
        raise HTTPException(status_code=404, detail="Libro no encontrado.")


@app.get("/api/books/{book_id}", response_model=BookDetail)
def get_book(book_id: str, lang: str = Query("es", pattern="^(es|en)$")):
    """Ficha rápida, SIN esperar a la IA: datos del libro y la descripción original.
    Si el resumen ya estaba hecho, viene directamente (resumida=True). Si no, el frontend
    lo pide después a /api/books/{id}/sinopsis y lo sustituye cuando llega."""
    _validar_id(book_id)
    if book_id.isdigit():
        base = dict(book_service.get_book(int(book_id)))
    else:
        try:
            base = dict(openlibrary.obra(book_id))
        except Exception:  # noqa: BLE001
            logger.exception("Fallo al pedir la obra a Open Library")
            raise HTTPException(status_code=404, detail="Libro no encontrado.")
        base.pop("descripcion", None)

    try:
        texto, fuente = _descripcion(book_id)
    except Exception:  # noqa: BLE001
        logger.exception("Fallo al obtener la descripción")
        texto, fuente = "", None

    with _resumenes_lock:
        hecho = _resumenes.get((book_id, lang))
    if hecho:
        sinopsis, resumida = hecho, True
    elif _ya_resumida(book_id, lang, texto):
        sinopsis, resumida = texto, True
    else:
        sinopsis, resumida = _recortar(texto), False
    return BookDetail(**{**base, "sinopsis": sinopsis, "sinopsis_fuente": fuente, "resumida": resumida})


@app.get("/api/books/{book_id}/sinopsis", response_model=Sinopsis)
def get_sinopsis(book_id: str, lang: str = Query("es", pattern="^(es|en)$")):
    """Resumen de la sinopsis hecho por la IA en el idioma pedido (lo lento, por separado)."""
    _validar_id(book_id)
    try:
        sinopsis, fuente = _resumir(book_id, lang)
    except Exception:  # noqa: BLE001
        logger.exception("Fallo al preparar la sinopsis")
        raise HTTPException(status_code=502, detail="No se pudo preparar la sinopsis.")
    return Sinopsis(sinopsis=sinopsis, sinopsis_fuente=fuente, resumida=True)


@app.post("/api/search", response_model=SearchResponse)
def search(req: SearchRequest):
    """Busca en la selección local y en Open Library. Si la consulta es descriptiva
    (más de 3 palabras), Groq la convierte antes en términos de búsqueda."""
    textos = TEXTOS[req.lang]
    local = book_service.search_local(req.query)
    terminos, tema, mensaje = req.query, None, ""

    if len(req.query.split()) > 3:
        try:
            interpretada = ai_service.interpretar_busqueda(req.query, req.lang)
            terminos, tema, mensaje = interpretada["busqueda"], interpretada["tema"], interpretada["mensaje"]
        except Exception:  # noqa: BLE001
            logger.exception("Fallo al interpretar la consulta con IA")
            mensaje = textos["fallback_ia"]

    try:
        internet = openlibrary.buscar(terminos, req.lang, tema=tema)
        if not internet and tema:  # el tema a veces restringe demasiado
            internet = openlibrary.buscar(terminos, req.lang)
    except Exception:  # noqa: BLE001
        logger.exception("Fallo al consultar Open Library")
        resultados = local
        return SearchResponse(
            mensaje=textos["sin_internet"] if local else textos["nada"], origen="local_fallback", resultados=resultados
        )

    resultados = _unir(local, internet)
    if not resultados:
        return SearchResponse(mensaje=textos["nada"], origen="internet", resultados=[])
    return SearchResponse(mensaje=mensaje, origen="internet", resultados=resultados)


@app.get("/api/explorar", response_model=SearchResponse)
def explorar(
    genero: str = Query(..., max_length=100),
    lang: str = Query("es", pattern="^(es|en)$"),
):
    """Libros de un género: primero la selección local y después Open Library."""
    local = book_service.filter_books(genero=genero)
    tema = openlibrary.TEMAS.get(genero)
    internet = []
    if tema:
        try:
            internet = openlibrary.buscar(None, lang, tema=tema, genero=genero)
        except Exception:  # noqa: BLE001
            logger.exception("Fallo al consultar Open Library")
    origen = "internet" if internet else "local"
    return SearchResponse(mensaje="", origen=origen, resultados=_unir(local, internet))


@app.post("/api/recommend", response_model=SearchResponse)
def recommend(req: RecommendRequest):
    """Recomendaciones de la selección local según los gustos del usuario (Groq)."""
    textos = TEXTOS[req.lang]
    libros = book_service.load_books()
    local = book_service.search_local(req.gustos)
    try:
        respuesta = ai_service.interpret_query(f"Recomiéndame libros según estos gustos: {req.gustos}", libros)
        ids = ai_service.validate_ids(respuesta.get("ids_recomendados"), libros)
        if not ids:
            raise ValueError("La IA no devolvió IDs válidos")
        por_id = {b["id"]: b for b in libros}
        return SearchResponse(
            mensaje=str(respuesta.get("mensaje") or textos["recomendaciones"]),
            origen="ia",
            resultados=[por_id[i] for i in ids],
        )
    except Exception:  # noqa: BLE001
        logger.exception("Fallo al consultar la IA; se usa búsqueda local")
        return SearchResponse(mensaje=textos["fallback_ia"] if local else textos["nada"], origen="local_fallback", resultados=local)
