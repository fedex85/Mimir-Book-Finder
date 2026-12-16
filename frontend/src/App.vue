<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from "vue";
import SearchBar from "./components/SearchBar.vue";
import BookList from "./components/BookList.vue";
import BookModal from "./components/BookModal.vue";
import Shelf from "./components/Shelf.vue";
import BookCover from "./components/BookCover.vue";
import LoadingSpinner from "./components/LoadingSpinner.vue";
import { buscarLibros, obtenerLibros, explorarGenero } from "./services/api.js";
import { t, tGenero, lengua, cambiarLengua } from "./i18n.js";
import { ZONAS, ZONA_POR_DEFECTO } from "./services/zonas.js";

const GENEROS = ["Novela", "Ciencia ficción", "Fantasía", "Misterio", "Ensayo", "Poesía", "Historia", "Realismo mágico"];
const CLAVE_HISTORIAL = "buscador-libros:historial";

const consulta = ref("");
const libros = ref([]);
const mensaje = ref("");
const error = ref("");
const cargando = ref(false);
const buscado = ref(false);
const generoActivo = ref("");
const historial = ref([]);
const seleccionado = ref(null);
const ORDENES = computed(() => [
  { id: "relevancia", texto: t("relevancia") },
  { id: "titulo", texto: t("tituloAZ") },
  { id: "anio-asc", texto: t("antiguos") },
  { id: "anio-desc", texto: t("recientesPrimero") },
]);
const IDIOMAS = computed(() => [
  { id: "todos", texto: t("todos") },
  { id: "es", texto: t("espanol") },
  { id: "en", texto: t("ingles") },
]);
const nombreZona = (z) => (z.region ? `${z.nombre}, ${z.region}` : t("restoEspana"));
const orden = ref("relevancia");
const idioma = ref("todos");

// Ordenar y filtrar por idioma se hace en el navegador, sin llamar al backend
const librosVisibles = computed(() => {
  let lista = idioma.value === "todos" ? [...libros.value] : libros.value.filter((l) => l.idioma === idioma.value);
  // Los libros sin año van al final
  if (orden.value === "anio-asc") lista.sort((a, b) => (a.anio ?? 9999) - (b.anio ?? 9999));
  else if (orden.value === "anio-desc") lista.sort((a, b) => (b.anio ?? -9999) - (a.anio ?? -9999));
  else if (orden.value === "titulo") lista.sort((a, b) => a.titulo.localeCompare(b.titulo, "es"));
  return lista;
});

// Vista inicial: estanterías por género. Con búsqueda o filtro: rejilla.
const vistaCatalogo = computed(() => !consulta.value && !generoActivo.value && !buscado.value);
const estantes = computed(() => {
  const grupos = new Map();
  for (const l of librosVisibles.value) {
    if (!grupos.has(l.genero)) grupos.set(l.genero, []);
    grupos.get(l.genero).push(l);
  }
  return [...grupos.entries()].sort((a, b) => b[1].length - a[1].length);
});

// Portadas del abanico de la cabecera (IDs del catálogo)
const ID_DESTACADOS = [20, 1, 13, 24, 16];
const catalogo = ref([]);
const destacados = computed(() =>
  ID_DESTACADOS.map((id) => catalogo.value.find((l) => l.id === id)).filter(Boolean)
);

// Zona para "Dónde encontrarlo cerca", recordada en el navegador
const CLAVE_ZONA = "buscador-libros:zona";
const zonaId = ref(ZONA_POR_DEFECTO);
try { zonaId.value = localStorage.getItem(CLAVE_ZONA) || ZONA_POR_DEFECTO; } catch { /* sin almacenamiento */ }
const zona = computed(() => ZONAS.find((z) => z.id === zonaId.value) || ZONAS[0]);
function cambiarZona(id) {
  zonaId.value = id;
  try { localStorage.setItem(CLAVE_ZONA, id); } catch { /* sin almacenamiento */ }
}

function cargarHistorial() {
  try {
    historial.value = JSON.parse(localStorage.getItem(CLAVE_HISTORIAL)) || [];
  } catch {
    historial.value = [];
  }
}
function borrarHistorial() {
  historial.value = [];
  try {
    localStorage.removeItem(CLAVE_HISTORIAL);
  } catch {
    /* sin almacenamiento */
  }
}
function guardarHistorial(q) {
  historial.value = [q, ...historial.value.filter((h) => h !== q)].slice(0, 5);
  try {
    localStorage.setItem(CLAVE_HISTORIAL, JSON.stringify(historial.value));
  } catch {
    /* sin almacenamiento: no pasa nada */
  }
}

// Cada búsqueda tiene un número. Si llega tarde la respuesta de una búsqueda anterior,
// se descarta para que no pise los resultados de la última.
let peticionActual = 0;

async function ejecutar(fn) {
  const mia = ++peticionActual;
  const esVigente = () => mia === peticionActual;
  cargando.value = true;
  error.value = "";
  try {
    await fn(esVigente);
  } catch (e) {
    if (!esVigente()) return;
    error.value = e.message;
    libros.value = [];
    mensaje.value = "";
  } finally {
    if (esVigente()) {
      cargando.value = false;
      buscado.value = true;
    }
  }
}

function buscar(q) {
  consulta.value = q;
  generoActivo.value = "";
  guardarHistorial(q);
  // El backend busca en la selección y en Open Library; con frases largas usa la IA
  return ejecutar(async (esVigente) => {
    const data = await buscarLibros(q);
    if (!esVigente()) return;
    libros.value = data.resultados;
    mensaje.value = data.mensaje;
  });
}

function filtrarGenero(genero, alternar = true) {
  if (alternar && generoActivo.value === genero) return reset();
  generoActivo.value = genero;
  consulta.value = "";
  return ejecutar(async (esVigente) => {
    const data = await explorarGenero(genero);
    if (!esVigente()) return;
    libros.value = data.resultados;
    mensaje.value = data.mensaje;
  });
}

function reset() {
  consulta.value = "";
  generoActivo.value = "";
  mensaje.value = "";
  error.value = "";
  buscado.value = false;
  const esta = peticionActual + 1;
  return ejecutar(async (esVigente) => {
    const todos = await obtenerLibros(); // en caché tras la primera vez
    if (!esVigente()) return;
    libros.value = todos;
    if (!catalogo.value.length) catalogo.value = todos;
  }).then(() => {
    if (esta === peticionActual) buscado.value = false;
  });
}

function alPulsarTecla(e) {
  if (e.key === "Escape") seleccionado.value = null;
}
onUnmounted(() => window.removeEventListener("keydown", alPulsarTecla));

// Al cambiar el idioma de la app, repetimos la búsqueda para traer mensajes en ese idioma
watch(lengua, () => {
  if (consulta.value) buscar(consulta.value);
  else if (generoActivo.value) filtrarGenero(generoActivo.value, false);
  else if (error.value) reset(); // vuelve a intentarlo y muestra el error en el nuevo idioma
});

onMounted(() => {
  window.addEventListener("keydown", alPulsarTecla);
  cargarHistorial();
  reset();
});
</script>

<template>
  <header class="cabecera">
    <div class="marca">
      <!-- El pozo de Mímir: brocal con ondas de agua -->
      <svg width="30" height="30" viewBox="0 0 32 32" fill="none" aria-hidden="true">
        <circle cx="16" cy="16" r="13" stroke="currentColor" stroke-width="1.5" />
        <circle cx="16" cy="16" r="8.5" stroke="currentColor" stroke-width="1.2" opacity="0.7" />
        <path d="M11.5 16.5c1.5-1.4 3-1.4 4.5 0s3 1.4 4.5 0" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" />
        <circle cx="16" cy="3" r="1.4" fill="currentColor" /><circle cx="16" cy="29" r="1.4" fill="currentColor" />
        <circle cx="3" cy="16" r="1.4" fill="currentColor" /><circle cx="29" cy="16" r="1.4" fill="currentColor" />
      </svg>
      <span class="nombre">
        <span class="mimir">{{ t("marca") }}</span>
        <span class="sub-marca">{{ t("marcaSub") }}</span>
      </span>
    </div>
    <div class="ajustes-cabecera">
    <div class="lenguas" role="group" :aria-label="t('lenguaApp')">
      <button type="button" :class="{ activo: lengua === 'es' }" :aria-pressed="lengua === 'es'" lang="es" @click="cambiarLengua('es')">ES</button>
      <button type="button" :class="{ activo: lengua === 'en' }" :aria-pressed="lengua === 'en'" lang="en" @click="cambiarLengua('en')">EN</button>
    </div>
    <label class="zona">
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M12 21s-7-6.1-7-11.5a7 7 0 0114 0C19 14.9 12 21 12 21z" /><circle cx="12" cy="9.5" r="2.5" /></svg>
      <span class="sr-only">{{ t("tuZona") }}</span>
      <select :value="zonaId" @change="cambiarZona($event.target.value)">
        <option v-for="z in ZONAS" :key="z.id" :value="z.id">{{ nombreZona(z) }}</option>
      </select>
    </label>
    </div>
  </header>

  <section class="hero">
    <div class="hero-texto">
      <h1>{{ t("titulo") }}</h1>
      <p class="sub">{{ t("subtitulo") }}</p>
      <SearchBar v-model="consulta" :cargando="cargando" @search="buscar" @reset="reset" />
      <div class="chips" role="group" :aria-label="t('filtrarGenero')">
        <button v-for="g in GENEROS" :key="g" type="button" :class="{ activo: generoActivo === g }" :aria-pressed="generoActivo === g" @click="filtrarGenero(g)">{{ tGenero(g) }}</button>
      </div>
      <p v-if="historial.length" class="recientes">
        <span>{{ t("recientes") }}</span>
        <button v-for="h in historial" :key="h" type="button" @click="buscar(h)">{{ h }}</button>
        <button type="button" class="borrar" @click="borrarHistorial">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M4 7h16M10 11v6M14 11v6M6 7l1 12a2 2 0 002 2h6a2 2 0 002-2l1-12M9 7V4h6v3" /></svg>
          {{ t("borrarHistorial") }}
        </button>
      </p>
    </div>

    <div class="abanico" aria-hidden="true">
      <div v-for="(l, i) in destacados" :key="l.id" class="carta" :style="{ '--i': i - 2 }">
        <BookCover :libro="l" />
      </div>
    </div>
  </section>

  <main class="contenido">
    <div v-if="!vistaCatalogo" class="barra">
      <div>
        <button type="button" class="volver" @click="reset">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M15 6l-6 6 6 6" /></svg>
          {{ t("todoCatalogo") }}
        </button>
        <h2>
          <template v-if="generoActivo">{{ tGenero(generoActivo) }}</template>
          <template v-else>{{ t("resultadosPara", { q: consulta }) }}</template>
        </h2>
        <p class="cuenta">{{ librosVisibles.length === 1 ? t("libros1") : t("librosN", { n: librosVisibles.length }) }}</p>
      </div>
      <div class="ajustes">
        <label>{{ t("ordenar") }}
          <select v-model="orden"><option v-for="o in ORDENES" :key="o.id" :value="o.id">{{ o.texto }}</option></select>
        </label>
        <label>{{ t("idiomaLibro") }}
          <select v-model="idioma"><option v-for="i in IDIOMAS" :key="i.id" :value="i.id">{{ i.texto }}</option></select>
        </label>
      </div>
    </div>

    <p v-if="error" class="error" role="alert">{{ error }}</p>
    <div v-else-if="mensaje" class="mensaje" role="status">
      <svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2l2.5 7.5L22 12l-7.5 2.5L12 22l-2.5-7.5L2 12l7.5-2.5z" fill="currentColor" /></svg>
      <p>{{ mensaje }}</p>
    </div>

    <LoadingSpinner v-if="cargando" />
    <template v-else-if="!error">
      <template v-if="vistaCatalogo">
        <Shelf
          v-for="[genero, lista] in estantes" :key="genero" :titulo="genero" :libros="lista"
          @detalle="seleccionado = $event" @ver-todo="filtrarGenero"
        />
      </template>
      <BookList v-else-if="librosVisibles.length" :libros="librosVisibles" @detalle="seleccionado = $event" />
      <p v-else class="vacio">{{ t("vacio") }}</p>
    </template>
  </main>

  <footer class="pie">{{ t("pie") }}</footer>

  <BookModal v-if="seleccionado" :libro="seleccionado" :zona="zona" @cerrar="seleccionado = null" />
</template>

<style scoped>
.cabecera { max-width: 1240px; margin: 0 auto; padding: 1.4rem 1.4rem 0; display: flex; align-items: center; justify-content: space-between; gap: 1rem; }
.ajustes-cabecera { display: flex; align-items: center; gap: 0.6rem; flex-wrap: wrap; justify-content: flex-end; }
.lenguas { display: inline-flex; padding: 3px; border-radius: 999px; border: 1px solid var(--piel-3); background: var(--piel-2); }
.lenguas button {
  min-width: 44px; min-height: 38px; padding: 0 0.7rem; border: none; border-radius: 999px; cursor: pointer;
  background: none; color: var(--niebla); font-weight: 600; font-size: 0.85rem; letter-spacing: 0.04em;
  transition: background 0.15s, color 0.15s;
}
.lenguas button:hover { color: var(--marfil); }
.lenguas button.activo { background: var(--oro); color: var(--piel); }
.zona { position: relative; display: inline-flex; align-items: center; color: var(--oro); }
.zona svg { position: absolute; left: 0.85rem; pointer-events: none; }
.zona select {
  min-height: 44px; padding: 0 2.2rem 0 2.3rem; border-radius: 999px; cursor: pointer; font-size: 0.92rem; appearance: none;
  border: 1px solid var(--piel-3); color: var(--marfil);
  background: var(--piel-2) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 24 24' fill='none' stroke='%23d6b46c' stroke-width='2.5'%3E%3Cpath d='M6 9l6 6 6-6'/%3E%3C/svg%3E") no-repeat right 0.85rem center;
}
.zona select:hover { border-color: var(--oro-suave); }
.marca { display: inline-flex; align-items: center; gap: 0.7rem; color: var(--oro); }
.nombre { display: flex; flex-direction: column; line-height: 1.05; }
.mimir { font: 500 1.45rem var(--serif); color: var(--marfil); letter-spacing: -0.01em; font-variation-settings: "opsz" 144, "SOFT" 50; }
.sub-marca { font-size: 0.78rem; color: var(--niebla); letter-spacing: 0.02em; }

.hero {
  max-width: 1240px; margin: 0 auto; padding: 3rem 1.4rem 3.5rem;
  display: grid; gap: 2.5rem; align-items: center;
}
.hero-texto { display: grid; gap: 1.3rem; max-width: 640px; }
h1 { margin: 0; font: 400 clamp(2.6rem, 7vw, 4.6rem)/1 var(--serif); letter-spacing: -0.035em; font-variation-settings: "opsz" 144, "SOFT" 50; }
.sub { margin: 0; max-width: 54ch; color: var(--niebla); font-size: 1.05rem; }
.chips { display: flex; flex-wrap: wrap; gap: 0.45rem; }
.chips button {
  min-height: 40px; padding: 0 1rem; border-radius: 999px; cursor: pointer; font-size: 0.92rem;
  background: var(--piel-2); color: var(--marfil); border: 1px solid var(--piel-3);
  transition: border-color 0.15s, background 0.15s, color 0.15s;
}
.chips button:hover { border-color: var(--oro-suave); background: var(--piel-3); }
.chips button.activo { background: var(--oro); color: var(--piel); border-color: var(--oro); font-weight: 600; }
.recientes { margin: 0; display: flex; flex-wrap: wrap; align-items: center; gap: 0.2rem 0.8rem; font-size: 0.9rem; color: var(--niebla); }
.recientes button { min-height: 36px; padding: 0; border: none; background: none; color: var(--marfil); cursor: pointer; font-size: 0.9rem; text-decoration: underline; text-decoration-color: var(--oro-suave); text-underline-offset: 4px; }
.recientes button:hover { color: var(--oro); }
.recientes button.borrar {
  display: inline-flex; align-items: center; gap: 0.35rem; min-height: 36px; padding: 0 0.8rem; margin-left: 0.2rem;
  border-radius: 999px; border: 1px solid var(--piel-3); text-decoration: none; color: var(--niebla); font-size: 0.85rem;
  transition: color 0.15s, border-color 0.15s;
}
.recientes button.borrar:hover { color: #f2c5bc; border-color: rgba(220, 110, 95, 0.5); }

/* Abanico de portadas: el gesto protagonista de la página */
.abanico { display: none; position: relative; height: 360px; }
.carta {
  position: absolute; left: 50%; bottom: 0; width: 170px; transform-origin: 50% 120%;
  transform: translateX(-50%) rotate(calc(var(--i) * 9deg)) translateY(calc(var(--i) * var(--i) * 6px));
  animation: repartir 0.9s var(--suave) backwards; animation-delay: calc((var(--i) + 2) * 70ms);
}
.carta { transition: transform 0.5s var(--suave); }
.abanico:hover .carta { transform: translateX(-50%) rotate(calc(var(--i) * 14deg)) translateY(calc(var(--i) * var(--i) * 9px - 14px)); }
.carta:nth-child(3) { z-index: 3; } .carta:nth-child(2), .carta:nth-child(4) { z-index: 2; }
@keyframes repartir { from { transform: translateX(-50%) rotate(0deg); opacity: 0; } }
@media (min-width: 960px) {
  .hero { grid-template-columns: 1.15fr 1fr; padding-top: 3.5rem; }
  .abanico { display: block; }
}

.contenido { max-width: 1240px; margin: 0 auto; padding: 1rem 1.4rem 4rem; }
.barra { display: flex; flex-wrap: wrap; gap: 1.2rem 2rem; align-items: end; justify-content: space-between; margin-bottom: 2.4rem; padding-bottom: 1.4rem; border-bottom: 1px solid var(--piel-3); }
.volver { display: inline-flex; align-items: center; gap: 0.3rem; min-height: 40px; padding: 0; border: none; background: none; color: var(--oro); font-weight: 600; cursor: pointer; }
.volver:hover { text-decoration: underline; text-underline-offset: 4px; }
.barra h2 { margin: 0.2rem 0 0; font: 400 clamp(1.7rem, 4vw, 2.3rem)/1.1 var(--serif); letter-spacing: -0.02em; }
.cuenta { margin: 0.3rem 0 0; color: var(--niebla); font-size: 0.92rem; }
.ajustes { display: flex; flex-wrap: wrap; gap: 0.8rem; }
.ajustes label { display: grid; gap: 0.25rem; font-size: 0.82rem; color: var(--niebla); }
.ajustes select {
  min-height: 44px; padding: 0 2.2rem 0 0.9rem; border-radius: 10px; cursor: pointer; font-size: 0.95rem;
  border: 1px solid var(--piel-3); color: var(--marfil); appearance: none;
  background: var(--piel-2) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 24 24' fill='none' stroke='%23d6b46c' stroke-width='2.5'%3E%3Cpath d='M6 9l6 6 6-6'/%3E%3C/svg%3E") no-repeat right 0.8rem center;
}
.ajustes select:hover { border-color: var(--oro-suave); }
.error { padding: 1rem 1.2rem; border-radius: var(--radio); background: rgba(190, 70, 60, 0.14); border: 1px solid rgba(220, 110, 95, 0.4); color: #f2c5bc; }
.mensaje { display: flex; gap: 0.8rem; align-items: flex-start; margin: 0 0 2.4rem; padding: 1.1rem 1.3rem; border-radius: var(--radio); background: var(--piel-2); border: 1px solid var(--oro-suave); max-width: 760px; }
.mensaje svg { color: var(--oro); flex: none; margin-top: 0.2rem; }
.mensaje p { margin: 0; font: italic 400 1.12rem/1.45 var(--serif); }
.vacio { padding: 3rem 0; max-width: 44ch; font: italic 400 1.25rem/1.45 var(--serif); color: var(--niebla); }
.pie { max-width: 1240px; margin: 0 auto; padding: 2rem 1.4rem 3rem; border-top: 1px solid var(--piel-3); font-size: 0.85rem; color: var(--niebla); }
</style>
