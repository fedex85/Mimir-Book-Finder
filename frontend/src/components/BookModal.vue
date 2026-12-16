<script setup>
import { ref, computed, onMounted, watch } from "vue";
import BookCover from "./BookCover.vue";
import { enlacesCompra, enlacesGratis, enlacesCercanos } from "../services/enlaces.js";
import { mapaDe } from "../services/zonas.js";
import { obtenerDetalle, obtenerSinopsis } from "../services/api.js";
import { t, tGenero, lengua } from "../i18n.js";

const props = defineProps({ libro: { type: Object, required: true }, zona: { type: Object, required: true } });
defineEmits(["cerrar"]);

const cerrar = ref(null);
const detalle = ref(null);
const cargandoSinopsis = ref(true);
const resumen = ref(null);     // resumen de la IA cuando llega
const resumiendo = ref(false); // mostrando la descripción original mientras se prepara el resumen
const copiado = ref(false);

// Datos combinados: lo que ya tenemos de la tarjeta + la ficha completa del backend
const libro = computed(() => ({ ...props.libro, ...(detalle.value || {}) }));
const sinopsis = computed(() => resumen.value?.sinopsis || detalle.value?.sinopsis || "");
const fuente = computed(() => resumen.value?.sinopsis_fuente ?? detalle.value?.sinopsis_fuente);

const compra = computed(() => enlacesCompra(libro.value));
const gratis = computed(() => enlacesGratis(libro.value));
const cercanos = computed(() => enlacesCercanos(libro.value, props.zona));
const bib = computed(() => props.zona.biblioteca);
const nombreIdioma = computed(() => ({ es: t("espanol"), en: t("ingles") })[libro.value.idioma] || "");

// 1) Ficha rápida con la descripción original. 2) Si hace falta, el resumen de la IA lo sustituye.
let vez = 0;
async function cargarDetalle() {
  const mia = ++vez; // si cambias de idioma a medias, la respuesta antigua se ignora
  cargandoSinopsis.value = true;
  resumen.value = null;
  resumiendo.value = false;
  try {
    const d = await obtenerDetalle(props.libro.id);
    if (mia !== vez) return;
    detalle.value = d;
    cargandoSinopsis.value = false;
    if (d.resumida) return;
    resumiendo.value = true;
    const r = await obtenerSinopsis(props.libro.id);
    if (mia === vez) resumen.value = r;
  } catch {
    if (mia === vez && !detalle.value) detalle.value = null;
  } finally {
    if (mia === vez) {
      cargandoSinopsis.value = false;
      resumiendo.value = false;
    }
  }
}

// El catálogo de bibliotecas no admite enlace directo: copiamos el título y lo abrimos
async function copiarTitulo(enlace) {
  try {
    await navigator.clipboard.writeText(enlace.copiar);
    copiado.value = true;
    setTimeout(() => (copiado.value = false), 4000);
  } catch {
    /* sin portapapeles: se abre igualmente */
  }
}

onMounted(() => {
  cerrar.value?.focus();
  cargarDetalle();
});
watch(lengua, cargarDetalle); // si cambias de idioma con la ficha abierta, se traduce la sinopsis
</script>

<template>
  <div class="fondo" @click.self="$emit('cerrar')">
    <div class="libro-abierto" role="dialog" aria-modal="true" aria-labelledby="ficha-titulo">
      <button ref="cerrar" class="cerrar" type="button" :aria-label="t('cerrar')" @click="$emit('cerrar')">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" /></svg>
      </button>

      <div class="izquierda">
        <div class="tapa"><BookCover :libro="libro" grande /></div>
        <dl class="datos">
          <div><dt>{{ t("genero") }}</dt><dd>{{ tGenero(libro.genero) }}</dd></div>
          <div v-if="libro.anio"><dt>{{ t("publicado") }}</dt><dd>{{ libro.anio }}</dd></div>
          <div v-if="nombreIdioma"><dt>{{ t("idioma") }}</dt><dd>{{ nombreIdioma }}</dd></div>
        </dl>
      </div>

      <div class="derecha">
        <h2 id="ficha-titulo">{{ libro.titulo }}</h2>
        <p class="autor">{{ t("de", { a: libro.autor }) }}</p>
        <div class="orla" aria-hidden="true"><span></span><svg width="14" height="14" viewBox="0 0 24 24"><path d="M12 2l2.5 7.5L22 12l-7.5 2.5L12 22l-2.5-7.5L2 12l7.5-2.5z" fill="currentColor" /></svg><span></span></div>

        <div v-if="cargandoSinopsis" class="cargando-sinopsis" role="status">
          <span class="linea-falsa"></span><span class="linea-falsa"></span><span class="linea-falsa corta"></span>
          <span class="sr-only">{{ t("cargandoSinopsis") }}</span>
        </div>
        <template v-else>
          <p v-if="resumiendo" class="resumiendo" role="status">
            <span class="punto" aria-hidden="true"></span>{{ t("resumiendo") }}
          </p>
          <Transition name="cambio" mode="out-in">
            <p v-if="sinopsis" :key="sinopsis" class="sinopsis" :class="{ original: resumiendo }">{{ sinopsis }}</p>
            <p v-else class="sin-sinopsis">{{ t("sinSinopsis") }}</p>
          </Transition>
          <p v-if="fuente === 'openlibrary' || fuente === 'google'" class="fuente">
            {{ fuente === "google" ? t("fuenteGoogle") : t("fuenteOL") }}
          </p>
        </template>
        <ul v-if="libro.palabras_clave?.length" class="temas"><li v-for="k in libro.palabras_clave" :key="k">{{ k }}</li></ul>

        <section class="cerca" aria-labelledby="cerca-titulo">
          <h3 id="cerca-titulo">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M12 21s-7-6.1-7-11.5a7 7 0 0114 0C19 14.9 12 21 12 21z" /><circle cx="12" cy="9.5" r="2.5" /></svg>
            {{ zona.region ? t("dondeEn", { z: zona.nombre }) : t("dondeCerca") }}
          </h3>
          <ul>
            <li v-for="e in cercanos" :key="e.id">
              <div>
                <strong>{{ e.nombre }}</strong>
                <p>{{ e.detalle }}</p>
                <p v-if="e.copiar && copiado" class="ok" role="status">{{ t("tituloCopiado") }}</p>
              </div>
              <a :href="e.url" target="_blank" rel="noopener noreferrer" @click="e.copiar && copiarTitulo(e)">
                {{ e.boton }}<span class="sr-only"> {{ t("nuevaPestana") }}</span>
              </a>
            </li>
          </ul>

          <div v-if="bib" class="biblioteca">
            <p class="recomendada">{{ t("bibRecomendada") }}</p>
            <strong>{{ bib.nombre }}</strong>
            <p>{{ bib.direccion }}</p>
            <p>{{ t("telefono") }}: <a class="tel" :href="`tel:+34${bib.telefono.replace(/\s/g, '')}`">{{ bib.telefono }}</a></p>
            <ul class="horario"><li v-for="h in bib.horario[lengua]" :key="h">{{ h }}</li></ul>
            <div class="acciones-bib">
              <a class="mapa" :href="mapaDe(bib.direccion)" target="_blank" rel="noopener noreferrer">{{ t("comoLlegar") }}<span class="sr-only"> {{ t("nuevaPestana") }}</span></a>
              <a class="todas" :href="zona.bibliotecas.directorio" target="_blank" rel="noopener noreferrer">{{ t("todasBibliotecas") }}<span class="sr-only"> {{ t("nuevaPestana") }}</span></a>
            </div>
            <p class="aviso">{{ t("avisoHorario") }}</p>
          </div>
        </section>

        <div class="donde">
          <h3>{{ t("comprarInternet") }}</h3>
          <ul>
            <li v-for="e in compra" :key="e.nombre">
              <a class="lleno" :href="e.url" target="_blank" rel="noopener noreferrer">{{ e.nombre }}
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M7 17L17 7M9 7h8v8" /></svg>
                <span class="sr-only">{{ t("nuevaPestana") }}</span>
              </a>
            </li>
          </ul>
          <h3>{{ t("leerGratis") }}</h3>
          <ul>
            <li v-for="e in gratis" :key="e.nombre">
              <a class="linea" :href="e.url" target="_blank" rel="noopener noreferrer">{{ e.nombre }}
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M7 17L17 7M9 7h8v8" /></svg>
                <span class="sr-only">{{ t("nuevaPestana") }}</span>
              </a>
            </li>
          </ul>
          <p class="nota">{{ t("notaEnlaces") }}</p>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.fondo {
  position: fixed; inset: 0; z-index: 30; display: grid; place-items: center; padding: 1rem;
  background: rgba(6, 12, 20, 0.72); backdrop-filter: blur(4px); animation: velo 0.2s ease-out;
}
.libro-abierto {
  position: relative; width: min(920px, 100%); max-height: 92vh; overflow-y: auto;
  display: grid; grid-template-columns: 1fr; border-radius: 10px;
  background: var(--pagina); color: var(--tinta);
  box-shadow: 0 40px 90px -30px rgba(0, 0, 0, 0.9); animation: abrir 0.34s var(--suave);
}
@media (min-width: 760px) { .libro-abierto { grid-template-columns: 300px 1fr; } }
.izquierda { background: var(--piel-2); color: var(--marfil); padding: 2.4rem 2rem 2rem; display: grid; gap: 1.8rem; align-content: start; justify-items: center; }
.tapa { width: min(200px, 60%); }
.datos { margin: 0; width: 100%; display: grid; gap: 0.7rem; }
.datos div { display: flex; justify-content: space-between; gap: 1rem; padding-bottom: 0.7rem; border-bottom: 1px solid var(--piel-3); }
.datos dt { color: var(--niebla); font-size: 0.88rem; }
.datos dd { margin: 0; font-weight: 500; text-align: right; }
.derecha { padding: 2.6rem 2.4rem 2.2rem; }
.cerrar {
  position: absolute; top: 0.7rem; right: 0.7rem; z-index: 2; width: 44px; height: 44px; display: grid; place-items: center;
  border: none; border-radius: 50%; background: rgba(28, 26, 23, 0.06); color: var(--tinta); cursor: pointer;
}
.cerrar:hover { background: rgba(28, 26, 23, 0.12); }
h2 { margin: 0; padding-right: 2.4rem; font: 500 clamp(1.9rem, 4vw, 2.6rem)/1.05 var(--serif); letter-spacing: -0.025em; }
.autor { margin: 0.45rem 0 0; font: italic 400 1.15rem var(--serif); color: var(--tinta-2); }
.orla { display: flex; align-items: center; gap: 0.6rem; margin: 1.3rem 0; color: var(--oro-tinta); max-width: 200px; }
.orla span { flex: 1; height: 1px; background: currentColor; opacity: 0.5; }
.sinopsis { margin: 0 0 1.1rem; max-width: 58ch; font: 400 1.1rem/1.65 var(--serif); }
.sinopsis::first-letter {
  float: left; margin: 0.08em 0.1em 0 0; font: 600 3.3em/0.8 var(--serif); color: var(--oro-tinta);
}
.cargando-sinopsis { display: grid; gap: 0.55rem; margin: 0.3rem 0 1.4rem; max-width: 58ch; }
.linea-falsa { height: 0.95rem; border-radius: 4px; background: linear-gradient(90deg, #e9e0cc, #f3ecdc, #e9e0cc); background-size: 200% 100%; animation: brillo 1.2s linear infinite; }
.linea-falsa.corta { width: 60%; }
@keyframes brillo { to { background-position: -200% 0; } }
.resumiendo { display: flex; align-items: center; gap: 0.5rem; margin: 0 0 0.7rem; font-size: 0.85rem; color: var(--oro-tinta); font-weight: 500; }
.punto { width: 8px; height: 8px; border-radius: 50%; background: var(--oro-tinta); animation: latido 1s ease-in-out infinite alternate; }
@keyframes latido { from { opacity: 0.25; transform: scale(0.8); } to { opacity: 1; transform: scale(1); } }
.sinopsis.original { color: var(--tinta-2); }
.cambio-enter-active { transition: opacity 0.35s ease, transform 0.35s var(--suave); }
.cambio-leave-active { transition: opacity 0.15s ease; }
.cambio-enter-from { opacity: 0; transform: translateY(4px); }
.cambio-leave-to { opacity: 0; }
.sin-sinopsis { margin: 0 0 1.1rem; max-width: 58ch; font: italic 400 1.02rem/1.6 var(--serif); color: var(--tinta-2); }
.fuente { margin: -0.4rem 0 1.1rem; font-size: 0.8rem; color: var(--tinta-2); }
.temas { list-style: none; margin: 0 0 1.8rem; padding: 0; display: flex; flex-wrap: wrap; gap: 0.4rem; }
.temas li { padding: 0.25rem 0.75rem; border-radius: 999px; border: 1px solid rgba(28, 26, 23, 0.15); font-size: 0.82rem; color: var(--tinta-2); }
.cerca { margin-bottom: 1.6rem; padding: 1.2rem 1.3rem; border-radius: 12px; background: #efe6d1; }
.cerca h3 { display: flex; align-items: center; gap: 0.45rem; margin-bottom: 0.8rem; }
.cerca h3 svg { color: var(--oro-tinta); }
.cerca ul { list-style: none; margin: 0; padding: 0; }
.cerca li { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 0.6rem 1rem; padding: 0.85rem 0; border-top: 1px solid rgba(28, 26, 23, 0.1); }
.cerca li:first-child { border-top: none; padding-top: 0.2rem; }
.cerca li > div { flex: 1 1 260px; }
.cerca strong { font-weight: 600; }
.cerca p { margin: 0.15rem 0 0; font-size: 0.86rem; color: var(--tinta-2); }
.cerca p.ok { color: #2f5d3a; font-weight: 500; }
.cerca a {
  display: inline-flex; align-items: center; min-height: 44px; padding: 0 1rem; border-radius: 999px; white-space: nowrap;
  background: var(--piel); color: var(--marfil); text-decoration: none; font-weight: 500; font-size: 0.9rem;
  transition: background 0.15s, transform 0.15s var(--suave);
}
.cerca a:hover { background: var(--piel-3); }
.cerca a:active { transform: scale(0.97); }
.biblioteca { margin-top: 0.6rem; padding: 1rem 1.1rem; border-radius: 10px; background: var(--pagina); border: 1px solid rgba(127, 95, 28, 0.3); }
.biblioteca .recomendada { margin: 0 0 0.25rem; color: var(--oro-tinta); font-weight: 600; font-size: 0.82rem; }
.biblioteca strong { font: 500 1.12rem/1.25 var(--serif); }
.biblioteca p { margin: 0.2rem 0 0; font-size: 0.9rem; color: var(--tinta); }
.cerca .biblioteca a.tel { display: inline; min-height: 0; padding: 0; background: none; color: var(--tinta); text-decoration: underline; text-underline-offset: 3px; font-size: inherit; border-radius: 0; }
.cerca .horario { list-style: none; margin: 0.6rem 0 0; padding: 0; font-size: 0.88rem; color: var(--tinta-2); }
.cerca .horario li { padding: 0.15rem 0; border: none; display: block; }
.acciones-bib { display: flex; flex-wrap: wrap; gap: 0.5rem 1rem; align-items: center; margin-top: 0.8rem; }
.cerca .biblioteca a.todas { background: none; color: var(--tinta); padding: 0; text-decoration: underline; text-underline-offset: 3px; text-decoration-color: rgba(28, 26, 23, 0.35); }
.cerca .biblioteca a.todas:hover { color: var(--oro-tinta); }
.biblioteca .aviso { margin-top: 0.7rem; font-size: 0.8rem; color: var(--tinta-2); }
.donde { padding-top: 1.4rem; border-top: 1px solid rgba(28, 26, 23, 0.12); }
h3 { margin: 0 0 0.6rem; font: 600 0.92rem var(--sans); color: var(--tinta); }
h3 + ul + h3 { margin-top: 1.3rem; }
.donde ul { list-style: none; margin: 0; padding: 0; display: flex; flex-wrap: wrap; gap: 0.5rem; }
.donde a {
  display: inline-flex; align-items: center; gap: 0.45rem; min-height: 44px; padding: 0 1.1rem; border-radius: 999px;
  text-decoration: none; font-weight: 500; font-size: 0.95rem; transition: background 0.15s, color 0.15s, transform 0.15s var(--suave);
}
.donde a:active { transform: scale(0.97); }
.lleno { background: var(--piel); color: var(--marfil); }
.lleno:hover { background: var(--piel-3); }
.linea { color: var(--piel); box-shadow: inset 0 0 0 1.5px var(--piel); }
.linea:hover { background: var(--piel); color: var(--marfil); }
.nota { margin: 1.1rem 0 0; font-size: 0.82rem; color: var(--tinta-2); max-width: 56ch; }
@keyframes velo { from { opacity: 0; } }
@keyframes abrir { from { opacity: 0; transform: translateY(18px) scale(0.98); } }
</style>
