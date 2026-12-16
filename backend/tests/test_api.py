"""Pruebas del backend. Las llamadas a internet (Open Library, Google Books, Groq) se simulan."""
import pytest
from fastapi.testclient import TestClient

from app import main
from app.main import app
from app.services import ai_service, book_service, openlibrary

client = TestClient(app)

LIBRO_OL = {
    "id": "OL1W", "titulo": "La ciudad y los perros", "autor": "Mario Vargas Llosa", "genero": "Novela",
    "anio": 1963, "idioma": "es", "sinopsis": "", "palabras_clave": [], "cover_id": 1, "origen": "openlibrary",
}


@pytest.fixture(autouse=True)
def sin_internet(monkeypatch):
    """Por defecto, ninguna prueba sale a internet."""
    def no_red(*a, **k):
        raise RuntimeError("sin red en las pruebas")

    monkeypatch.setattr(openlibrary, "buscar", no_red)
    monkeypatch.setattr(openlibrary, "obra", no_red)
    monkeypatch.setattr(openlibrary, "descripcion_google", no_red)
    monkeypatch.setattr(ai_service, "interpretar_busqueda", no_red)
    monkeypatch.setattr(ai_service, "resumir_sinopsis", no_red)
    monkeypatch.setattr(ai_service, "traducir", no_red)
    monkeypatch.setattr(ai_service, "interpret_query", no_red)
    main._descripcion.cache_clear()
    main._resumenes.clear()


def test_busqueda_local_por_titulo():
    r = client.post("/api/search", json={"query": "Cien años de soledad"})
    assert r.status_code == 200
    assert r.json()["resultados"][0]["titulo"] == "Cien años de soledad"


def test_busqueda_local_por_autor():
    titulos = [b["titulo"] for b in book_service.search_local("garcia marquez")]
    assert "Cien años de soledad" in titulos


def test_id_inexistente_devuelve_404():
    assert client.get("/api/books/99999").status_code == 404
    assert client.get("/api/books/no-valido").status_code == 404


def test_consulta_vacia_devuelve_422():
    assert client.post("/api/search", json={"query": ""}).status_code == 422
    assert client.post("/api/search", json={"query": "   "}).status_code == 422


def test_consulta_demasiado_larga_devuelve_422():
    assert client.post("/api/search", json={"query": "a" * 300}).status_code == 422


def test_fallback_local_cuando_fallan_ia_e_internet():
    r = client.post("/api/search", json={"query": "quiero una novela con dragones y mucha aventura"})
    data = r.json()
    assert r.status_code == 200
    assert data["origen"] == "local_fallback"
    assert len(data["resultados"]) > 0


def test_resultados_de_internet_se_unen_sin_duplicados(monkeypatch):
    duplicado = {**LIBRO_OL, "id": "OL2W", "titulo": "Cien años de soledad", "autor": "Gabriel García Márquez"}
    monkeypatch.setattr(openlibrary, "buscar", lambda *a, **k: [duplicado, LIBRO_OL])
    r = client.post("/api/search", json={"query": "soledad"})
    titulos = [b["titulo"] for b in r.json()["resultados"]]
    assert titulos.count("Cien años de soledad") == 1
    assert "La ciudad y los perros" in titulos


def test_ficha_rapida_trae_descripcion_original_sin_usar_ia(monkeypatch):
    original = "Texto original " * 10
    monkeypatch.setattr(openlibrary, "obra", lambda i: {**LIBRO_OL, "descripcion": original})
    # resumir_sinopsis lanza error (fixture): si la ficha la llamara, fallaría
    data = client.get("/api/books/OL1W", params={"lang": "en"}).json()
    assert data["sinopsis"] == original
    assert data["resumida"] is False
    assert data["sinopsis_fuente"] == "openlibrary"


def test_sinopsis_resumida_y_guardada_en_memoria(monkeypatch):
    monkeypatch.setattr(openlibrary, "obra", lambda i: {**LIBRO_OL, "descripcion": "Texto original " * 10})
    llamadas = []
    monkeypatch.setattr(ai_service, "resumir_sinopsis", lambda d, t, l: llamadas.append(l) or f"Resumen en {l}")
    data = client.get("/api/books/OL1W/sinopsis", params={"lang": "en"}).json()
    assert data["sinopsis"] == "Resumen en en"
    # La segunda vez la ficha ya llega resumida y no se vuelve a llamar a la IA
    ficha = client.get("/api/books/OL1W", params={"lang": "en"}).json()
    assert ficha["sinopsis"] == "Resumen en en" and ficha["resumida"] is True
    client.get("/api/books/OL1W/sinopsis", params={"lang": "en"})
    assert llamadas == ["en"]


def test_si_la_ia_falla_queda_la_descripcion_original(monkeypatch):
    monkeypatch.setattr(openlibrary, "obra", lambda i: {**LIBRO_OL, "descripcion": "Texto original " * 10})
    data = client.get("/api/books/OL1W/sinopsis").json()
    assert data["sinopsis"].startswith("Texto original")


def test_seleccion_en_espanol_no_usa_ia():
    data = client.get("/api/books/1").json()
    assert data["resumida"] is True
    assert data["sinopsis"].startswith("La historia de la familia Buendía")


def test_sin_descripcion_no_se_inventa_sinopsis(monkeypatch):
    monkeypatch.setattr(openlibrary, "obra", lambda i: {**LIBRO_OL, "descripcion": ""})
    monkeypatch.setattr(openlibrary, "descripcion_google", lambda *a: "")
    data = client.get("/api/books/OL1W").json()
    assert data["sinopsis"] == ""
    assert data["sinopsis_fuente"] is None
    assert data["resumida"] is True  # no hay nada que resumir: el frontend no pide más


def test_recomendaciones_ignoran_ids_inventados(monkeypatch):
    monkeypatch.setattr(
        ai_service, "interpret_query", lambda q, b: {"ids_recomendados": [19, 99999, "x", 19], "mensaje": "ok"}
    )
    r = client.post("/api/recommend", json={"gustos": "dragones y aventuras épicas"})
    assert [b["id"] for b in r.json()["resultados"]] == [19]


def test_limpiar_descripcion_quita_html_y_notas():
    texto = "<p>Una <b>gran</b> novela ([source][1])</p>\n----------\n[1]: http://x"
    assert openlibrary.limpiar_descripcion(texto) == "Una gran novela"


def test_health_y_listado():
    assert client.get("/api/health").json() == {"status": "ok"}
    assert len(client.get("/api/books").json()) >= 30
    assert client.get("/api/books", params={"genero": "poesia"}).json()
