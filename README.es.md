# Mímir

[English](README.md) · **Español**

Un buscador de libros sencillo. Busca por título, autor o género, o describe lo que te apetece leer
(*«una novela de misterio en un tren»*). Cada libro muestra su portada, una sinopsis breve, dónde comprarlo,
cómo leerlo gratis de forma legal y qué bibliotecas y librerías cercanas lo tienen.

*Mímir es el guardián del pozo de la sabiduría en la mitología nórdica.*

![Portada](docs/inicio.jpg)

| Resultados de búsqueda | Ficha del libro |
|---|---|
| ![Resultados](docs/resultados.jpg) | ![Ficha del libro](docs/ficha.jpg) |

## Qué hace

- Busca en directo entre millones de libros de **Open Library**. No necesita base de datos.
- Entiende búsquedas escritas con tus palabras gracias a la IA (**Groq**).
- Sinopsis reales: salen de Open Library o Google Books y la IA las resume. No se inventa nada.
- Interfaz en **español e inglés**.
- «Dónde encontrarlo»: librerías con el libro en stock, bibliotecas públicas, préstamo de libros electrónicos y mapa.
- Funciona también sin clave de IA (solo se pierden los resúmenes y la búsqueda con frases).

## Tecnologías

| Parte | Tecnología |
|---|---|
| Backend | **Python 3.11+**, **FastAPI**, Uvicorn, Pydantic, httpx |
| IA | **API de Groq** con el modelo `openai/gpt-oss-20b` |
| Datos de libros | **API de Open Library** (búsqueda y portadas), API de Google Books (sinopsis de respaldo) |
| Frontend | **Vue 3** (Composition API), **Vite**, CSS puro, sin librerías de interfaz |
| Pruebas | **pytest** (las llamadas a internet se simulan) |

## Cómo ejecutarlo en tu ordenador

Necesitas **Python 3.11+** y **Node.js 20.19+**. La clave de Groq es opcional y gratuita
(se consigue en [console.groq.com](https://console.groq.com) → *API Keys*).

**1. Backend** (primera terminal)

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate            # Windows
# source .venv/bin/activate       # macOS / Linux
pip install -r requirements.txt
copy .env.example .env            # Windows  (macOS / Linux: cp .env.example .env)
uvicorn app.main:app --port 8000
```

Abre `backend/.env` y pega tu clave de Groq en `GROQ_API_KEY` (opcional).

**2. Frontend** (segunda terminal)

```bash
cd frontend
npm ci
npm run dev
```

**3.** Abre <http://localhost:5173>.

**Pruebas:** dentro de `backend`, con el entorno virtual activo, ejecuta `pytest`.

## Estructura

```
backend/    API con FastAPI: búsqueda, fichas y resúmenes con IA
  app/      código (main.py, services/, data/books.json)
  tests/    pruebas con pytest
frontend/   aplicación Vue 3
  src/      componentes, traducciones (i18n.js) y llamadas a la API
docs/       capturas de pantalla
```

## Licencia

[MIT](LICENSE)
