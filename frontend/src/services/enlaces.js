// Enlaces de búsqueda (no a fichas concretas): llevan a resultados del libro en cada tienda o biblioteca.
import { t, lengua } from "../i18n.js";

const q = (libro) => encodeURIComponent(`${libro.titulo} ${libro.autor}`);

export function enlacesCompra(libro) {
  return [
    { nombre: "Amazon", url: `https://www.amazon.es/s?k=${q(libro)}&i=stripbooks` },
    { nombre: "Casa del Libro", url: `https://www.casadellibro.com/busqueda-generica?busqueda=${q(libro)}` },
    { nombre: "Google Books", url: `https://www.google.com/search?tbm=bks&q=${q(libro)}` },
  ];
}

// Opciones legales y gratuitas. Project Gutenberg solo para obras antiguas (probable dominio público).
export function enlacesGratis(libro) {
  const lista = [{ nombre: t("openLibraryPrestamo"), url: `https://openlibrary.org/search?q=${q(libro)}` }];
  if (libro.anio && libro.anio <= 1930) {
    lista.push({
      nombre: t("gutenberg"),
      url: `https://www.gutenberg.org/ebooks/search/?query=${encodeURIComponent(libro.titulo)}`,
    });
  }
  return lista;
}

// Sitios físicos y préstamo cerca de la zona elegida
export function enlacesCercanos(libro, zona) {
  const lista = [
    {
      id: "librerias",
      nombre: t("libreriasStock"),
      detalle: t("libreriasStockDetalle"),
      url: `https://www.todostuslibros.com/busquedas?keyword=${q(libro)}`,
      boton: t("verLibrerias"),
    },
  ];
  if (zona.bibliotecas) {
    lista.push({
      id: "bibliotecas",
      nombre: zona.bibliotecas.nombre,
      detalle: t("bibliotecasDetalle"),
      url: zona.bibliotecas.url,
      copiar: libro.titulo,
      boton: zona.biblioteca ? t("verSiEsta", { b: zona.biblioteca.corto[lengua.value] }) : t("buscarBibliotecas"),
    });
  }
  if (zona.ebiblio) {
    lista.push({
      id: "ebiblio",
      nombre: zona.ebiblio.nombre,
      detalle: t("ebiblioDetalle"),
      url: zona.ebiblio.buscar(encodeURIComponent(libro.titulo)),
      boton: t("buscarEbiblio"),
    });
  }
  const donde = zona.region ? `${zona.nombre}, ${zona.region}` : "cerca de mí";
  lista.push({
    id: "mapa",
    nombre: zona.region ? t("libreriasEn", { z: zona.nombre }) : t("libreriasCercanas"),
    detalle: t("mapaDetalle"),
    url: `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(`librerías ${donde}`)}`,
    boton: t("abrirMapa"),
  });
  return lista;
}
