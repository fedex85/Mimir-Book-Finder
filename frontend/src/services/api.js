// Todas las llamadas al backend. La clave de Groq NUNCA está aquí: vive solo en el backend.
import { t, lengua } from "../i18n.js";

// Dirección del backend: se configura con VITE_API_URL (ver frontend/.env.example)
const BASE_URL = (import.meta.env.VITE_API_URL || "http://localhost:8000").replace(/\/$/, "");

async function pedir(ruta, opciones) {
  let res;
  try {
    res = await fetch(`${BASE_URL}${ruta}`, opciones);
  } catch {
    throw new Error(t("errorConexion"));
  }
  if (res.status === 422) throw new Error(t("errorValidacion"));
  if (!res.ok) throw new Error(t("errorGeneral"));
  return res.json();
}

// Búsqueda en la selección + Open Library -> { mensaje, origen, resultados }
export function buscarLibros(query) {
  return pedir("/api/search", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query, lang: lengua.value }),
  });
}

// Libros de un género (selección + Open Library) -> { mensaje, origen, resultados }
export function explorarGenero(genero) {
  const params = new URLSearchParams({ genero, lang: lengua.value });
  return pedir(`/api/explorar?${params}`);
}

// Selección local completa (estanterías de la portada). Se pide una sola vez por visita.
let catalogo = null;
export function obtenerLibros() {
  catalogo ??= pedir("/api/books").catch((e) => {
    catalogo = null; // si falla, se reintenta la próxima vez
    throw e;
  });
  return catalogo;
}

// Ficha con sinopsis en la lengua de la app. Se guarda la petición en curso o terminada,
// así que abrir dos veces el mismo libro (o pasar el ratón antes de abrirlo) no repite trabajo.
const fichas = new Map();
export function obtenerDetalle(id) {
  const clave = `${id}:${lengua.value}`;
  if (!fichas.has(clave)) {
    const params = new URLSearchParams({ lang: lengua.value });
    const promesa = pedir(`/api/books/${encodeURIComponent(id)}?${params}`).catch((e) => {
      fichas.delete(clave);
      throw e;
    });
    fichas.set(clave, promesa);
  }
  return fichas.get(clave);
}

// Resumen de la sinopsis hecho por la IA (lo lento). También se guarda para no repetirlo.
const resumenes = new Map();
export function obtenerSinopsis(id) {
  const clave = `${id}:${lengua.value}`;
  if (!resumenes.has(clave)) {
    const params = new URLSearchParams({ lang: lengua.value });
    const promesa = pedir(`/api/books/${encodeURIComponent(id)}/sinopsis?${params}`).catch((e) => {
      resumenes.delete(clave);
      throw e;
    });
    resumenes.set(clave, promesa);
  }
  return resumenes.get(clave);
}

// Pedir la ficha por adelantado (al pasar el ratón). Con resumen = true, también el resumen
// de la IA, para que al abrir el libro ya esté hecho.
export function precargarDetalle(id, resumen = false) {
  obtenerDetalle(id)
    .then((d) => (resumen && !d.resumida ? obtenerSinopsis(id) : null))
    .catch(() => {});
}
