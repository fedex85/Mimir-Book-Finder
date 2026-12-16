"""Búsqueda local sencilla y explicable sobre el catálogo JSON."""
import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "books.json"
MAX_RESULTADOS = 12

# Palabras muy comunes que no aportan a la búsqueda
STOPWORDS = {
    "de", "la", "el", "los", "las", "un", "una", "unos", "unas", "y", "o", "en", "con",
    "que", "por", "para", "del", "al", "me", "mi", "se", "lo", "su", "sobre", "como",
    "quiero", "busco", "libro", "libros", "algo", "tipo", "es", "a",
}


@lru_cache(maxsize=1)
def load_books() -> list[dict]:
    """Carga el catálogo una sola vez."""
    with open(DATA_PATH, encoding="utf-8") as f:
        return json.load(f)


def normalize(texto: str) -> str:
    """Minúsculas y sin acentos: 'Márquez' -> 'marquez'."""
    texto = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in texto if unicodedata.category(c) != "Mn")


def _singular(palabra: str) -> str:
    """Quita el plural más común ('dragones' -> 'dragon', 'libros' -> 'libro')."""
    if len(palabra) > 4 and palabra.endswith("es"):
        return palabra[:-2]
    if len(palabra) > 3 and palabra.endswith("s"):
        return palabra[:-1]
    return palabra


def tokenize(texto: str) -> list[str]:
    palabras = re.findall(r"\w+", normalize(texto))
    return [_singular(p) for p in palabras if p not in STOPWORDS and len(p) > 1]


@lru_cache(maxsize=1)
def _por_id() -> dict[int, dict]:
    return {b["id"]: b for b in load_books()}


def get_book(book_id: int) -> dict | None:
    return _por_id().get(book_id)


def _campos(book: dict) -> list[tuple[str, int]]:
    """Textos normalizados del libro con su peso: título 3, autor 3, género 2, claves 2, sinopsis 1."""
    return [
        (normalize(book["titulo"]), 3),
        (normalize(book["autor"]), 3),
        (normalize(book["genero"]), 2),
        (normalize(" ".join(book.get("palabras_clave", []))), 2),
        (normalize(book["sinopsis"]), 1),
    ]


@lru_cache(maxsize=1)
def _indice() -> list[tuple[dict, list[tuple[str, int]]]]:
    """Se normaliza el catálogo una sola vez, no en cada búsqueda."""
    return [(b, _campos(b)) for b in load_books()]


def score_book(book: dict, tokens: list[str], campos: list[tuple[str, int]] | None = None) -> int:
    """Suma puntos por cada palabra de la consulta que aparece en el libro."""
    campos = campos or _campos(book)
    return sum(peso for token in tokens for texto, peso in campos if token in texto)


def search_local(query: str, limit: int = MAX_RESULTADOS) -> list[dict]:
    """Devuelve los libros que coinciden, de mayor a menor puntuación."""
    tokens = tokenize(query)
    if not tokens:
        return []
    puntuados = [(score_book(b, tokens, campos), b) for b, campos in _indice()]
    puntuados = [(s, b) for s, b in puntuados if s > 0]
    puntuados.sort(key=lambda par: (-par[0], par[1]["titulo"]))
    return [b for _, b in puntuados[:limit]]


def filter_books(q: str | None = None, genero: str | None = None, autor: str | None = None) -> list[dict]:
    """Filtros de GET /api/books."""
    libros = load_books()
    if genero:
        g = normalize(genero)
        libros = [b for b in libros if g in normalize(b["genero"])]
    if autor:
        a = normalize(autor)
        libros = [b for b in libros if a in normalize(b["autor"])]
    if q:
        # Una sola búsqueda: da a la vez qué libros coinciden y en qué orden
        orden = {b["id"]: i for i, b in enumerate(search_local(q, limit=len(load_books())))}
        libros = sorted((b for b in libros if b["id"] in orden), key=lambda b: orden[b["id"]])
    return libros
