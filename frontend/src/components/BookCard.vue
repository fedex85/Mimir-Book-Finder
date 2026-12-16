<script setup>
import { ref } from "vue";
import BookCover from "./BookCover.vue";
import { precargarDetalle } from "../services/api.js";

const props = defineProps({ libro: { type: Object, required: true } });
defineEmits(["detalle"]);

// Inclinación 3D que sigue al ratón. Solo con ratón (no en táctil) y si el sistema no pide menos movimiento.
const puedeMover =
  typeof window !== "undefined" &&
  window.matchMedia("(hover: hover) and (pointer: fine)").matches &&
  !window.matchMedia("(prefers-reduced-motion: reduce)").matches;

const tapa = ref(null);
let marco = 0;

function mover(e) {
  if (!puedeMover || !tapa.value) return;
  const r = tapa.value.getBoundingClientRect();
  const x = (e.clientX - r.left) / r.width;  // 0 a 1
  const y = (e.clientY - r.top) / r.height;  // 0 a 1
  cancelAnimationFrame(marco);
  marco = requestAnimationFrame(() => {
    const s = tapa.value?.style;
    if (!s) return;
    s.setProperty("--rx", `${(0.5 - y) * 16}deg`);
    s.setProperty("--ry", `${(x - 0.5) * 18}deg`);
    s.setProperty("--gx", `${x * 100}%`);
    s.setProperty("--gy", `${y * 100}%`);
  });
}

// Si el ratón se queda un momento sobre el libro, pedimos ya su ficha
// A los 250 ms se pide la ficha (barata). Si el ratón sigue ahí a los 700 ms, también el resumen
// de la IA: así no se gasta cuota de Groq con solo pasar el ratón por encima de la estantería.
let espera = 0;
let esperaResumen = 0;
function entrar() {
  clearTimeout(espera);
  clearTimeout(esperaResumen);
  espera = setTimeout(() => precargarDetalle(props.libro.id), 250);
  esperaResumen = setTimeout(() => precargarDetalle(props.libro.id, true), 700);
}

function soltar() {
  clearTimeout(espera);
  clearTimeout(esperaResumen);
  cancelAnimationFrame(marco);
  const s = tapa.value?.style;
  if (!s) return;
  s.setProperty("--rx", "0deg");
  s.setProperty("--ry", "0deg");
}
</script>

<template>
  <button type="button" class="libro" @click="$emit('detalle', libro)" @pointerenter="entrar" @pointermove="mover" @pointerleave="soltar" @focus="entrar">
    <span ref="tapa" class="tapa">
      <BookCover :libro="libro" />
      <span class="brillo" aria-hidden="true"></span>
    </span>
    <span class="titulo">{{ libro.titulo }}</span>
    <span class="autor">{{ libro.autor }}<template v-if="libro.anio">, {{ libro.anio }}</template></span>
  </button>
</template>

<style scoped>
.libro {
  display: flex; flex-direction: column; width: 100%; padding: 0; text-align: left; cursor: pointer;
  background: none; border: none; color: inherit; perspective: 900px;
}
.tapa {
  --rx: 0deg; --ry: 0deg; --gx: 50%; --gy: 0%;
  position: relative; display: block; border-radius: 3px 8px 8px 3px;
  transform-style: preserve-3d;
  transition: transform 0.45s var(--suave), filter 0.3s ease;
  will-change: transform;
}
/* Al pasar el ratón: el libro se levanta, se inclina hacia el cursor y su sombra crece */
.libro:hover .tapa {
  transform: translateY(-10px) rotateX(var(--rx)) rotateY(var(--ry)) scale(1.03);
  transition: transform 0.12s ease-out, filter 0.3s ease;
  filter: drop-shadow(0 22px 22px rgba(0, 0, 0, 0.45));
}
.brillo {
  position: absolute; inset: 0; border-radius: inherit; pointer-events: none; opacity: 0;
  background: radial-gradient(circle at var(--gx) var(--gy), rgba(255, 244, 214, 0.35), transparent 55%);
  mix-blend-mode: soft-light; transition: opacity 0.3s ease;
}
.libro:hover .brillo { opacity: 1; }
.libro:active .tapa { transform: translateY(-4px) scale(0.98); }
.libro:focus-visible { outline: none; }
.libro:focus-visible .tapa { transform: translateY(-6px); outline: 2px solid var(--oro); outline-offset: 4px; }
.titulo {
  margin-top: 0.85rem; font: 500 1.02rem/1.25 var(--serif); color: var(--marfil); transition: color 0.2s;
  display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;
}
.autor { margin-top: 0.2rem; font-size: 0.88rem; color: var(--niebla); }
.libro:hover .titulo { color: var(--oro); }
@media (prefers-reduced-motion: reduce) {
  .libro:hover .tapa { transform: none; }
}
</style>
