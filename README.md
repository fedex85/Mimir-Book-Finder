# Mímir

**English** · [Español](README.es.md)

A simple book finder. Search by title, author or genre, or just describe what you feel like reading
(*"a mystery novel on a train"*). Each book shows its cover, a short synopsis, where to buy it,
how to read it for free legally, and which libraries and bookshops near you have it.

*Mímir is the guardian of the well of wisdom in Norse mythology.*

![Home page](docs/inicio.jpg)

| Search results | Book details |
|---|---|
| ![Search results](docs/resultados.jpg) | ![Book details](docs/ficha.jpg) |

## Features

- Searches millions of books live on **Open Library**. No database needed.
- Understands natural-language searches with AI (**Groq**).
- Real synopses: taken from Open Library or Google Books and summarised by the AI. Nothing is made up.
- Interface in **Spanish and English**.
- "Where to find it": bookshops with the book in stock, public libraries, e-book loans and a map.
- Works without an AI key too (you only lose the summaries and the natural-language search).

## Built with

| Part | Technology |
|---|---|
| Backend | **Python 3.11+**, **FastAPI**, Uvicorn, Pydantic, httpx |
| AI | **Groq API** with the `openai/gpt-oss-20b` model |
| Book data | **Open Library API** (search and covers), Google Books API (backup synopses) |
| Frontend | **Vue 3** (Composition API), **Vite**, plain CSS, no UI libraries |
| Tests | **pytest** (internet calls are simulated) |

## Run it on your computer

You need **Python 3.11+** and **Node.js 20.19+**. A free Groq key is optional
(get one at [console.groq.com](https://console.groq.com) → *API Keys*).

**1. Backend** (first terminal)

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate            # Windows
# source .venv/bin/activate       # macOS / Linux
pip install -r requirements.txt
copy .env.example .env            # Windows  (macOS / Linux: cp .env.example .env)
uvicorn app.main:app --port 8000
```

Open `backend/.env` and paste your Groq key in `GROQ_API_KEY` (optional).

**2. Frontend** (second terminal)

```bash
cd frontend
npm ci
npm run dev
```

**3.** Open <http://localhost:5173>.

**Tests:** inside `backend`, with the virtual environment active, run `pytest`.

## Project structure

```
backend/    FastAPI API: search, book details, AI summaries
  app/      code (main.py, services/, data/books.json)
  tests/    pytest tests
frontend/   Vue 3 app
  src/      components, translations (i18n.js) and API calls
docs/       screenshots
```

## License

[MIT](LICENSE)
