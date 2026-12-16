// Textos de la interfaz en español e inglés. t("clave", { var }) devuelve el texto en la lengua activa.
import { ref } from "vue";

const CLAVE = "buscador-libros:lengua";

function inicial() {
  try {
    const guardada = localStorage.getItem(CLAVE);
    if (guardada === "es" || guardada === "en") return guardada;
  } catch {
    /* sin almacenamiento */
  }
  return (navigator.language || "es").toLowerCase().startsWith("en") ? "en" : "es";
}

export const lengua = ref(inicial());

export function cambiarLengua(l) {
  lengua.value = l;
  document.documentElement.lang = l;
  document.title = TEXTOS[l].tituloPestana;
  try {
    localStorage.setItem(CLAVE, l);
  } catch {
    /* sin almacenamiento */
  }
}

const TEXTOS = {
  es: {
    marca: "Mímir",
    marcaSub: "buscador de libros",
    tituloPestana: "Mímir, buscador de libros",
    tuZona: "Tu zona",
    lenguaApp: "Idioma de la aplicación",
    titulo: "Encuentra tu próxima lectura.",
    subtitulo: "Escribe un título o un autor, o describe con tus palabras qué te apetece: «una novela de misterio en un tren», «algo de fantasía para el verano».",
    placeholder: "Busca por título, autor, género o idea...",
    buscarLibros: "Buscar libros",
    buscar: "Buscar",
    limpiar: "Limpiar búsqueda",
    filtrarGenero: "Filtrar por género",
    recientes: "Buscaste hace poco:",
    borrarHistorial: "Borrar búsquedas",
    todoCatalogo: "Todo el catálogo",
    resultadosPara: "Resultados para «{q}»",
    libros1: "1 libro",
    librosN: "{n} libros",
    ordenar: "Ordenar",
    idiomaLibro: "Idioma del libro",
    relevancia: "Relevancia",
    tituloAZ: "Título (A–Z)",
    antiguos: "Más antiguos primero",
    recientesPrimero: "Más recientes primero",
    todos: "Todos",
    espanol: "Español",
    ingles: "Inglés",
    vacio: "No encontramos nada con esa búsqueda. Prueba con menos palabras, otro género, o quita el filtro de idioma.",
    pie: "Resultados y portadas de Open Library. Los enlaces de compra abren una búsqueda en cada tienda.",
    cargando: "Buscando en la biblioteca…",
    verTodo: "Ver todo",
    anteriores: "Anteriores",
    siguientes: "Siguientes",
    verFicha: "Ver ficha de {t}",
    portadaDe: "Portada de {t}",
    portadaGenerica: "Portada de {t} (diseño genérico)",
    autorDesconocido: "Autor desconocido",
    seleccion: "Selección",
    // ficha
    cerrar: "Cerrar",
    genero: "Género",
    publicado: "Publicado",
    idioma: "Idioma",
    de: "de {a}",
    cargandoSinopsis: "Preparando la sinopsis…",
    resumiendo: "Descripción original. Preparando un resumen en español…",
    sinSinopsis: "No hemos encontrado una descripción fiable de este libro. Puedes leer más en Open Library o en la web de la editorial.",
    fuenteOL: "Sinopsis basada en la descripción de Open Library.",
    fuenteGoogle: "Sinopsis basada en la descripción de Google Books.",
    dondeEn: "Dónde encontrarlo en {z}",
    dondeCerca: "Dónde encontrarlo cerca",
    tituloCopiado: "Título copiado. Pégalo en el buscador del catálogo.",
    nuevaPestana: "(se abre en una pestaña nueva)",
    bibRecomendada: "Biblioteca recomendada",
    telefono: "Teléfono",
    comoLlegar: "Cómo llegar",
    todasBibliotecas: "Todas las bibliotecas de Asturias (PDF)",
    avisoHorario: "Horario del directorio oficial de la Red de Bibliotecas de Asturias. Puede cambiar en verano y festivos: llama antes si vas a propósito.",
    comprarInternet: "Comprar en internet",
    leerGratis: "Leer gratis, de forma legal",
    notaEnlaces: "Cada enlace abre una búsqueda del libro en ese sitio. Precio y disponibilidad dependen de cada uno.",
    // enlaces cercanos
    libreriasStock: "Librerías con el libro en stock",
    libreriasStockDetalle: "Todostuslibros muestra qué librerías lo tienen. Ajusta tu ubicación en su web la primera vez.",
    verLibrerias: "Ver librerías",
    bibliotecasDetalle: "El catálogo indica en qué biblioteca hay un ejemplar y si está disponible. Copiamos el título para que solo tengas que pegarlo.",
    verSiEsta: "Ver si está en {b}",
    buscarBibliotecas: "Buscar en las bibliotecas",
    ebiblioDetalle: "Préstamo gratuito de libro electrónico o audiolibro con tu carné de biblioteca.",
    buscarEbiblio: "Buscar en eBiblio",
    libreriasEn: "Librerías en {z}",
    libreriasCercanas: "Librerías cercanas",
    mapaDetalle: "Direcciones y horarios en Google Maps.",
    abrirMapa: "Abrir mapa",
    openLibraryPrestamo: "Open Library (préstamo)",
    gutenberg: "Project Gutenberg (dominio público)",
    restoEspana: "Resto de España",
    // errores
    errorConexion: "No se pudo conectar con el servidor. ¿Está arrancado el backend?",
    errorGeneral: "Ha ocurrido un error. Inténtalo de nuevo.",
    errorValidacion: "La búsqueda no puede estar vacía y debe tener menos de 300 caracteres.",
  },
  en: {
    marca: "Mímir",
    marcaSub: "book finder",
    tituloPestana: "Mímir, book finder",
    tuZona: "Your area",
    lenguaApp: "App language",
    titulo: "Find your next read.",
    subtitulo: "Type a title or an author, or describe in your own words what you feel like: “a mystery novel on a train”, “some fantasy for the summer”.",
    placeholder: "Search by title, author, genre or idea...",
    buscarLibros: "Search books",
    buscar: "Search",
    limpiar: "Clear search",
    filtrarGenero: "Filter by genre",
    recientes: "Recent searches:",
    borrarHistorial: "Clear searches",
    todoCatalogo: "Whole catalogue",
    resultadosPara: "Results for “{q}”",
    libros1: "1 book",
    librosN: "{n} books",
    ordenar: "Sort",
    idiomaLibro: "Book language",
    relevancia: "Relevance",
    tituloAZ: "Title (A–Z)",
    antiguos: "Oldest first",
    recientesPrimero: "Newest first",
    todos: "All",
    espanol: "Spanish",
    ingles: "English",
    vacio: "Nothing matches that search. Try fewer words, another genre, or remove the language filter.",
    pie: "Results and covers from Open Library. Shop links open a search on each store.",
    cargando: "Searching the library…",
    verTodo: "See all",
    anteriores: "Previous",
    siguientes: "Next",
    verFicha: "View details of {t}",
    portadaDe: "Cover of {t}",
    portadaGenerica: "Cover of {t} (generic design)",
    autorDesconocido: "Unknown author",
    seleccion: "Picks",
    cerrar: "Close",
    genero: "Genre",
    publicado: "Published",
    idioma: "Language",
    de: "by {a}",
    cargandoSinopsis: "Preparing the synopsis…",
    resumiendo: "Original description. Preparing an English summary…",
    sinSinopsis: "We couldn't find a reliable description of this book. You can read more on Open Library or the publisher's website.",
    fuenteOL: "Synopsis based on the Open Library description.",
    fuenteGoogle: "Synopsis based on the Google Books description.",
    dondeEn: "Where to find it in {z}",
    dondeCerca: "Where to find it nearby",
    tituloCopiado: "Title copied. Paste it into the catalogue search box.",
    nuevaPestana: "(opens in a new tab)",
    bibRecomendada: "Recommended library",
    telefono: "Phone",
    comoLlegar: "Get directions",
    todasBibliotecas: "All libraries in Asturias (PDF)",
    avisoHorario: "Opening hours from the official directory of the Asturias Library Network. They may change in summer and on holidays: call ahead if you're going specially.",
    comprarInternet: "Buy online",
    leerGratis: "Read for free, legally",
    notaEnlaces: "Each link opens a search for the book on that site. Price and availability depend on each one.",
    libreriasStock: "Bookshops with it in stock",
    libreriasStockDetalle: "Todostuslibros shows which bookshops have it. Set your location on their site the first time.",
    verLibrerias: "See bookshops",
    bibliotecasDetalle: "The catalogue shows which library has a copy and whether it's available. We copy the title so you only need to paste it.",
    verSiEsta: "Check {b}",
    buscarBibliotecas: "Search the libraries",
    ebiblioDetalle: "Free e-book or audiobook loans with your library card.",
    buscarEbiblio: "Search eBiblio",
    libreriasEn: "Bookshops in {z}",
    libreriasCercanas: "Nearby bookshops",
    mapaDetalle: "Addresses and opening hours on Google Maps.",
    abrirMapa: "Open map",
    openLibraryPrestamo: "Open Library (borrow)",
    gutenberg: "Project Gutenberg (public domain)",
    restoEspana: "Rest of Spain",
    errorConexion: "Couldn't connect to the server. Is the backend running?",
    errorGeneral: "Something went wrong. Please try again.",
    errorValidacion: "The search can't be empty and must be under 300 characters.",
  },
};

document.documentElement.lang = lengua.value;
document.title = TEXTOS[lengua.value].tituloPestana;

export function t(clave, vars = {}) {
  let texto = TEXTOS[lengua.value][clave] ?? TEXTOS.es[clave] ?? clave;
  for (const [k, v] of Object.entries(vars)) texto = texto.replaceAll(`{${k}}`, v);
  return texto;
}

const GENEROS_EN = {
  "Novela": "Fiction",
  "Ciencia ficción": "Science fiction",
  "Fantasía": "Fantasy",
  "Misterio": "Mystery",
  "Ensayo": "Essays",
  "Poesía": "Poetry",
  "Historia": "History",
  "Realismo mágico": "Magic realism",
  "Cuentos": "Short stories",
  "Divulgación científica": "Popular science",
  "Otros": "Other",
};

export function tGenero(g) {
  return lengua.value === "en" ? GENEROS_EN[g] || g : g;
}
