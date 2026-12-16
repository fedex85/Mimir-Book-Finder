<script setup>
import { ref, onMounted, onBeforeUnmount } from "vue";
import BookCard from "./BookCard.vue";
import { t, tGenero } from "../i18n.js";

defineProps({ titulo: String, libros: Array });
defineEmits(["detalle", "ver-todo"]);

const pista = ref(null);
const alInicio = ref(true);
const alFinal = ref(false);

function actualizar() {
  const el = pista.value;
  if (!el) return;
  alInicio.value = el.scrollLeft < 8;
  alFinal.value = el.scrollLeft + el.clientWidth >= el.scrollWidth - 8;
}
function mover(dir) {
  const el = pista.value;
  el.scrollBy({ left: dir * el.clientWidth * 0.85, behavior: "smooth" });
}
onMounted(() => { actualizar(); window.addEventListener("resize", actualizar); });
onBeforeUnmount(() => window.removeEventListener("resize", actualizar));
</script>

<template>
  <section class="estante" :aria-label="tGenero(titulo)">
    <header>
      <h2>{{ tGenero(titulo) }} <span>{{ libros.length }}</span></h2>
      <div class="acciones">
        <button type="button" class="ver" @click="$emit('ver-todo', titulo)">{{ t("verTodo") }}</button>
        <button type="button" class="flecha" :disabled="alInicio" :aria-label="t('anteriores')" @click="mover(-1)">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M15 6l-6 6 6 6" /></svg>
        </button>
        <button type="button" class="flecha" :disabled="alFinal" :aria-label="t('siguientes')" @click="mover(1)">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M9 6l6 6-6 6" /></svg>
        </button>
      </div>
    </header>
    <ul ref="pista" class="pista" @scroll.passive="actualizar">
      <li v-for="libro in libros" :key="libro.id"><BookCard :libro="libro" @detalle="$emit('detalle', $event)" /></li>
    </ul>
  </section>
</template>

<style scoped>
.estante { margin-bottom: 3.2rem; }
header { display: flex; align-items: center; justify-content: space-between; gap: 1rem; margin-bottom: 1.1rem; }
h2 { margin: 0; font: 500 1.55rem/1.2 var(--serif); letter-spacing: -0.015em; }
h2 span { margin-left: 0.4rem; font: 500 0.9rem var(--sans); color: var(--niebla); }
.acciones { display: flex; align-items: center; gap: 0.35rem; }
.ver { min-height: 44px; padding: 0 0.9rem; border: none; background: none; color: var(--oro); font-weight: 600; cursor: pointer; border-radius: 999px; }
.ver:hover { background: var(--piel-2); }
.flecha {
  width: 40px; height: 40px; display: grid; place-items: center; border-radius: 50%; cursor: pointer;
  border: 1px solid var(--piel-3); background: var(--piel-2); color: var(--marfil);
}
.flecha:hover:not(:disabled) { border-color: var(--oro); color: var(--oro); }
.flecha:disabled { opacity: 0.3; cursor: default; }
.pista {
  list-style: none; margin: 0 -1.4rem; padding: 0.6rem 1.4rem 1rem; display: grid; grid-auto-flow: column;
  grid-auto-columns: 148px; gap: 1.6rem; overflow-x: auto; scroll-snap-type: x mandatory; scroll-padding: 0 1.4rem;
  scrollbar-width: none;
}
.pista::-webkit-scrollbar { display: none; }
.pista li { scroll-snap-align: start; }
@media (min-width: 720px) { .pista { grid-auto-columns: 172px; gap: 2rem; } }
@media (max-width: 600px) { .flecha { display: none; } }
</style>
