// Portadas desde Open Library (API pública, sin clave). Si no hay portada, la tarjeta usa un diseño propio.
const CLAVE = "buscador-libros:portadas:v1";
const cache = new Map(Object.entries(leer()));

function leer() {
  try {
    return JSON.parse(localStorage.getItem(CLAVE)) || {};
  } catch {
    return {};
  }
}
function guardar() {
  try {
    localStorage.setItem(CLAVE, JSON.stringify(Object.fromEntries(cache)));
  } catch {
    /* sin almacenamiento: no pasa nada */
  }
}

// Devuelve la URL de la portada o null si no se encuentra
export async function obtenerPortada(libro) {
  if (libro.cover_id) return `https://covers.openlibrary.org/b/id/${libro.cover_id}-M.jpg`;
  if (cache.has(String(libro.id))) return cache.get(String(libro.id));
  let url = null;
  try {
    const params = new URLSearchParams({
      title: libro.titulo,
      author: libro.autor,
      limit: "1",
      fields: "cover_i",
    });
    const res = await fetch(`https://openlibrary.org/search.json?${params}`);
    if (res.ok) {
      const data = await res.json();
      const id = data.docs?.[0]?.cover_i;
      if (id) url = `https://covers.openlibrary.org/b/id/${id}-M.jpg`;
    }
  } catch {
    return null; // fallo de red: no se guarda en caché para reintentar luego
  }
  cache.set(String(libro.id), url);
  guardar();
  return url;
}
