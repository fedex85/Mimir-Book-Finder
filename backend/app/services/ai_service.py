"""Servicio de IA con Groq. La clave se lee SIEMPRE de la variable de entorno GROQ_API_KEY."""
import json
import logging
import os
from functools import lru_cache

from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("buscador.ai")

MODEL = "openai/gpt-oss-20b"
# gpt-oss "piensa" antes de responder. Para estas tareas sencillas basta con poco razonamiento,
# y es lo que más reduce el tiempo de respuesta de Groq.
EXTRA = {"reasoning_effort": "low"}
TIMEOUT_S = 15
MAX_RECOMENDACIONES = 8

_client = None


def get_client():
    """Crea el cliente de Groq la primera vez (así la app arranca aunque no haya clave)."""
    global _client
    if _client is None:
        from groq import Groq

        # Si Groq tarda, mejor fallar rápido y usar el plan B que dejar al usuario esperando
        _client = Groq(api_key=os.environ["GROQ_API_KEY"], timeout=TIMEOUT_S, max_retries=1)
    return _client


def interpret_query(query: str, books: list[dict]) -> dict:
    """Pide a Groq que interprete la consulta y elija libros SOLO del catálogo."""
    catalogo = [
        {
            "id": b["id"],
            "titulo": b["titulo"],
            "autor": b["autor"],
            "genero": b["genero"],
            "palabras_clave": b["palabras_clave"],
        }
        for b in books
    ]

    completion = get_client().chat.completions.create(
        model=MODEL,
        temperature=0.2,
        response_format={"type": "json_object"},
        extra_body=EXTRA,
        messages=[
            {
                "role": "system",
                "content": (
                    "Eres un bibliotecario experto. Responde SIEMPRE en JSON válido. "
                    "Solo puedes recomendar libros que aparezcan en el catálogo proporcionado. "
                    "No inventes títulos, autores ni IDs."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Consulta del usuario: {query}\n\n"
                    f"Catálogo: {json.dumps(catalogo, ensure_ascii=False)}\n\n"
                    "Devuelve un objeto con las claves: intencion (texto), "
                    "filtros (objeto con genero, autor, idioma y palabras_clave), "
                    "ids_recomendados (lista de IDs del catálogo) y mensaje "
                    "(una frase breve en español explicando la selección)."
                ),
            },
        ],
    )

    return json.loads(completion.choices[0].message.content)


def validate_ids(ids, books: list[dict], limit: int = MAX_RECOMENDACIONES) -> list[int]:
    """Descarta IDs inventados, duplicados o con tipo incorrecto y limita la cantidad."""
    validos = {b["id"] for b in books}
    resultado: list[int] = []
    if not isinstance(ids, list):
        return resultado
    for i in ids:
        if isinstance(i, int) and not isinstance(i, bool) and i in validos and i not in resultado:
            resultado.append(i)
        if len(resultado) >= limit:
            break
    return resultado


NOMBRE_LENGUA = {"es": "español", "en": "inglés"}


def _json_chat(sistema: str, usuario: str, temperatura: float = 0.2) -> dict:
    completion = get_client().chat.completions.create(
        model=MODEL,
        temperature=temperatura,
        response_format={"type": "json_object"},
        extra_body=EXTRA,
        messages=[{"role": "system", "content": sistema}, {"role": "user", "content": usuario}],
    )
    return json.loads(completion.choices[0].message.content)


@lru_cache(maxsize=256)
def interpretar_busqueda(query: str, lang: str = "es") -> dict:
    """Convierte una petición en lenguaje natural en términos para buscar en Open Library."""
    datos = _json_chat(
        "Eres un bibliotecario experto. Responde SIEMPRE en JSON válido.",
        (
            f"Petición del lector: {query}\n\n"
            "Devuelve un objeto con estas claves:\n"
            "- busqueda: 2 a 6 palabras clave para buscar en el catálogo de Open Library "
            "(títulos, autores o temas; preferiblemente en inglés, que es como están los temas).\n"
            "- tema: un tema de Open Library en inglés y en minúsculas con guiones bajos "
            "(por ejemplo fantasy, mystery, science_fiction, historical_fiction) o null.\n"
            f"- mensaje: una frase breve en {NOMBRE_LENGUA[lang]} explicando qué vas a buscar.\n"
            "No inventes títulos concretos si el lector no los menciona."
        ),
    )
    busqueda = str(datos.get("busqueda") or "").strip()[:120]
    tema = datos.get("tema")
    tema = str(tema).strip().lower()[:40] if tema else None
    return {"busqueda": busqueda or query, "tema": tema or None, "mensaje": str(datos.get("mensaje") or "")}


def resumir_sinopsis(descripcion: str, titulo: str, lang: str = "es") -> str:
    """Resume una descripción REAL del libro en el idioma de la app, sin añadir información."""
    datos = _json_chat(
        "Eres un editor literario. Responde SIEMPRE en JSON válido con la clave 'sinopsis'.",
        (
            f"Libro: {titulo}\n\nDescripción original:\n{descripcion[:4000]}\n\n"
            f"Escribe una sinopsis de 3 a 5 frases en {NOMBRE_LENGUA[lang]}, clara y atractiva, "
            "SIN revelar el final. Usa SOLO información que aparezca en la descripción original: "
            "no añadas personajes, hechos ni opiniones que no estén ahí."
        ),
        temperatura=0.3,
    )
    return str(datos.get("sinopsis") or "").strip()


@lru_cache(maxsize=256)
def traducir(texto: str, lang: str = "en") -> str:
    """Traduce un texto breve al idioma indicado."""
    datos = _json_chat(
        "Eres un traductor literario. Responde SIEMPRE en JSON válido con la clave 'texto'.",
        f"Traduce al {NOMBRE_LENGUA[lang]} sin añadir nada:\n\n{texto}",
    )
    return str(datos.get("texto") or "").strip()
