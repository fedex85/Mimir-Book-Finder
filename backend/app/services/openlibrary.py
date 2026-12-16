"""Búsqueda en vivo en Open Library (y Google Books como respaldo de la descripción).

No hay base de datos: cada consulta va a internet. Solo se guarda en memoria una caché
pequeña de fichas ya pedidas, que se pierde al reiniciar el servidor.
"""
import html
import logging
import re
import threading
import time
from functools import lru_cache

import httpx

logger = logging.getLogger("buscador.openlibrary")

OL = "https://openlibrary.org"
GOOGLE_BOOKS = "https://www.googleapis.com/books/v1/volumes"
HEADERS = {"User-Agent": "BuscadorDeLibros/1.0 (proyecto personal de aprendizaje)"}
TIMEOUT = httpx.Timeout(8.0)
CAMPOS = "key,title,author_name,first_publish_year,cover_i,subject,language"
LANG3 = {"es": "spa", "en": "eng"}

# Géneros de la app -> temas (subjects) de Open Library
TEMAS = {
    "Novela": "fiction",
    "Ciencia ficción": "science_fiction",
    "Fantasía": "fantasy",
    "Misterio": "mystery",
    "Ensayo": "essays",
    "Poesía": "poetry",
    "Historia": "history",
    "Realismo mágico": "magic_realism",
}

# Para asignar un género de la app a partir de los temas de Open Library (el orden importa)
_PISTAS = [
    ("magic realism", "Realismo mágico"),
    ("science fiction", "Ciencia ficción"),
    ("fantasy", "Fantasía"),
    ("mystery", "Misterio"),
    ("detective", "Misterio"),
    ("thriller", "Misterio"),
    ("poetry", "Poesía"),
    ("poesía", "Poesía"),
    ("essays", "Ensayo"),
    ("history", "Historia"),
    ("historia", "Historia"),
    ("fiction", "Novela"),
    ("novela", "Novela"),
]


# Un único cliente HTTP reutiliza las conexiones (evita repetir el saludo TLS en cada petición)
_http = httpx.Client(headers=HEADERS, timeout=TIMEOUT, follow_redirects=True)

# Caché de búsquedas en memoria, 10 minutos. No es una base de datos: se pierde al reiniciar.
_CACHE_TTL = 600
_cache: dict[tuple, tuple[float, list[dict]]] = {}
_cache_lock = threading.Lock()


def _get(url: str, params: dict | None = None) -> dict:
    r = _http.get(url, params=params)
    r.raise_for_status()
    return r.json()


def _genero(temas: list[str]) -> str:
    texto = " | ".join(temas).lower()
    for pista, genero in _PISTAS:
        if pista in texto:
            return genero
    return "Otros"


def _idioma(codigos: list[str], preferido: str) -> str:
    if LANG3.get(preferido) in codigos:
        return preferido
    for corto, largo in LANG3.items():
        if largo in codigos:
            return corto
    return ""


def _a_libro(doc: dict, lang: str, genero: str | None = None) -> dict:
    temas = doc.get("subject") or []
    autores = doc.get("author_name") or []
    return {
        "id": doc["key"].split("/")[-1],
        "titulo": doc.get("title", "").strip(),
        "autor": ", ".join(autores[:2]) or "Autor desconocido",
        "genero": genero or _genero(temas),
        "anio": doc.get("first_publish_year"),
        "idioma": _idioma(doc.get("language") or [], lang),
        "sinopsis": "",
        "palabras_clave": [t for t in temas if len(t) < 30][:5],
        "cover_id": doc.get("cover_i"),
        "origen": "openlibrary",
    }


def buscar(q: str | None, lang: str = "es", tema: str | None = None, genero: str | None = None, limite: int = 24) -> list[dict]:
    """Busca obras en Open Library. Devuelve libros con el formato de la app (sin sinopsis)."""
    clave_cache = (q, lang, tema, genero, limite)
    with _cache_lock:
        guardado = _cache.get(clave_cache)
    if guardado and time.monotonic() - guardado[0] < _CACHE_TTL:
        return [dict(libro) for libro in guardado[1]]

    params = {"fields": CAMPOS, "limit": limite, "lang": lang}
    if q:
        params["q"] = q
    if tema:
        params["subject"] = tema
    docs = _get(f"{OL}/search.json", params).get("docs", [])
    libros, vistos = [], set()
    for doc in docs:
        if not doc.get("key") or not doc.get("title"):
            continue
        libro = _a_libro(doc, lang, genero)
        clave = (libro["titulo"].lower(), libro["autor"].lower())  # quita ediciones repetidas
        if clave in vistos:
            continue
        vistos.add(clave)
        libros.append(libro)
    with _cache_lock:
        if len(_cache) > 300:  # límite sencillo de tamaño
            _cache.clear()
        _cache[clave_cache] = (time.monotonic(), libros)
    return [dict(libro) for libro in libros]


def limpiar_descripcion(texto: str | None) -> str:
    """Quita HTML, enlaces de Markdown y notas como '([source][1])' que trae Open Library."""
    if not texto:
        return ""
    texto = html.unescape(re.sub(r"<[^>]+>", " ", texto))
    texto = re.split(r"\n-{3,}|\n\s*\[1\]:", texto)[0]       # corta notas al pie
    texto = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", texto)  # [texto](url) -> texto
    texto = re.sub(r"\(\s*\[[^\]]*\]\[\d+\]\s*\)", "", texto)
    return re.sub(r"\s+", " ", texto).strip()


@lru_cache(maxsize=256)
def obra(work_id: str) -> dict:
    """Ficha de una obra: título, autor, año, temas, portada y descripción original (si la hay)."""
    w = _get(f"{OL}/works/{work_id}.json")
    desc = w.get("description")
    if isinstance(desc, dict):
        desc = desc.get("value")
    autor = "Autor desconocido"
    try:
        clave = w["authors"][0]["author"]["key"]
        autor = _get(f"{OL}{clave}.json").get("name", autor)
    except Exception:  # noqa: BLE001 - el autor es opcional
        pass
    temas = w.get("subjects") or []
    anio = None
    m = re.search(r"\d{4}", str(w.get("first_publish_date", "")))
    if m:
        anio = int(m.group())
    return {
        "id": work_id,
        "titulo": w.get("title", ""),
        "autor": autor,
        "genero": _genero(temas),
        "anio": anio,
        "idioma": "",
        "palabras_clave": [t for t in temas if len(t) < 30][:5],
        "cover_id": (w.get("covers") or [None])[0],
        "origen": "openlibrary",
        "descripcion": limpiar_descripcion(desc),
    }


@lru_cache(maxsize=256)
def descripcion_google(titulo: str, autor: str, lang: str) -> str:
    """Descripción de la editorial desde Google Books (respaldo cuando Open Library no tiene)."""
    q = f'intitle:"{titulo}"'
    if autor and autor != "Autor desconocido":
        q += f' inauthor:"{autor}"'
    for idioma in (lang, None):  # primero en el idioma de la app, luego en cualquiera
        params = {"q": q, "maxResults": 3, "printType": "books"}
        if idioma:
            params["langRestrict"] = idioma
        for item in _get(GOOGLE_BOOKS, params).get("items", []):
            texto = limpiar_descripcion(item.get("volumeInfo", {}).get("description"))
            if len(texto) > 80:
                return texto
    return ""
