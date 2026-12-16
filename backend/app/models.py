"""Modelos de datos (Pydantic) de la API."""
from typing import Literal

from pydantic import BaseModel, Field, field_validator

Lengua = Literal["es", "en"]


class Book(BaseModel):
    # Libros de la selección local: id numérico. Libros de Open Library: id de obra, p. ej. "OL45883W".
    id: int | str
    titulo: str
    autor: str
    genero: str
    anio: int | None = None
    idioma: str = ""
    sinopsis: str = ""
    palabras_clave: list[str] = []
    cover_id: int | None = None  # id de portada en Open Library (opcional)
    origen: str = "seleccion"    # "seleccion" (books.json) u "openlibrary"


class BookDetail(Book):
    sinopsis_fuente: str | None = None  # "seleccion", "openlibrary", "google" o None si no hay
    # False: la sinopsis es la descripción original y hay que pedir el resumen a /sinopsis
    resumida: bool = True


class Sinopsis(BaseModel):
    sinopsis: str
    sinopsis_fuente: str | None = None
    resumida: bool = True


def _limpiar(valor: str) -> str:
    valor = valor.strip()
    if not valor:
        raise ValueError("La consulta no puede estar vacía.")
    return valor


class SearchRequest(BaseModel):
    query: str = Field(..., max_length=299, description="Texto de búsqueda (máx. 299 caracteres)")
    lang: Lengua = "es"

    @field_validator("query")
    @classmethod
    def query_no_vacia(cls, v: str) -> str:
        return _limpiar(v)


class RecommendRequest(BaseModel):
    gustos: str = Field(..., max_length=299, description="Gustos del usuario en lenguaje natural")
    lang: Lengua = "es"

    @field_validator("gustos")
    @classmethod
    def gustos_no_vacios(cls, v: str) -> str:
        return _limpiar(v)


class SearchResponse(BaseModel):
    mensaje: str
    origen: str  # "internet", "ia", "local" o "local_fallback"
    resultados: list[Book]
