"""Rellena el campo `cover_id` de books.json con datos reales de Open Library.

Uso (desde la carpeta backend, con internet):
    python scripts/completar_portadas.py

Solo guarda un cover_id cuando Open Library devuelve un resultado; no inventa nada.
Si un libro no se encuentra, se deja sin cover_id y el frontend usa su búsqueda o la portada genérica.
"""
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

RUTA = Path(__file__).resolve().parent.parent / "app" / "data" / "books.json"


def buscar_cover_id(titulo: str, autor: str):
    params = urllib.parse.urlencode({"title": titulo, "author": autor, "limit": 1, "fields": "cover_i"})
    with urllib.request.urlopen(f"https://openlibrary.org/search.json?{params}", timeout=15) as r:
        docs = json.load(r).get("docs", [])
    return docs[0].get("cover_i") if docs else None


def main():
    libros = json.loads(RUTA.read_text(encoding="utf-8"))
    encontrados = 0
    for libro in libros:
        if libro.get("cover_id"):
            encontrados += 1
            continue
        try:
            cid = buscar_cover_id(libro["titulo"], libro["autor"])
        except Exception as e:  # noqa: BLE001
            print(f"  ! {libro['titulo']}: {e}")
            continue
        if cid:
            libro["cover_id"] = cid
            encontrados += 1
            print(f"  ✓ {libro['titulo']}")
        else:
            print(f"  - {libro['titulo']}: sin portada")
        time.sleep(0.3)  # respetar el servicio
    RUTA.write_text(json.dumps(libros, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\nListo: {encontrados}/{len(libros)} libros con portada.")


if __name__ == "__main__":
    main()
