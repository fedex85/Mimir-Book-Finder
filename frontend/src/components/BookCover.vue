<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from "vue";
import { obtenerPortada } from "../services/portadas.js";
import { t } from "../i18n.js";

const props = defineProps({ libro: { type: Object, required: true }, grande: Boolean });

const url = ref(null);
const fallo = ref(false);
const cargada = ref(false);
const raiz = ref(null);
let observador = null;

// Sin imagen: tapa de tela con filete dorado; el color depende del género
const TELAS = [
  ["#6b2232", "#451421"], ["#24503f", "#163528"], ["#2b4268", "#1b2b47"],
  ["#7b5a22", "#553c12"], ["#4a3a5e", "#2f243f"], ["#3d4b55", "#273239"],
];
const tela = computed(() => {
  let h = 0;
  for (const c of props.libro.genero) h = (h * 31 + c.charCodeAt(0)) >>> 0;
  return TELAS[h % TELAS.length];
});

async function cargar() { url.value = await obtenerPortada(props.libro); }
onMounted(() => {
  if (!("IntersectionObserver" in window)) return cargar();
  observador = new IntersectionObserver(([e]) => {
    if (e.isIntersecting) { observador.disconnect(); cargar(); }
  }, { rootMargin: "300px" });
  observador.observe(raiz.value);
});
onBeforeUnmount(() => observador?.disconnect());
</script>

<template>
  <div ref="raiz" class="portada" :class="{ grande }">
    <img
      v-if="url && !fallo" :src="url" :alt="t('portadaDe', { t: libro.titulo })" loading="lazy"
      :class="{ visible: cargada }" @load="cargada = true" @error="fallo = true"
    />
    <div v-else class="tapa" :style="{ '--a': tela[0], '--b': tela[1] }" role="img" :aria-label="t('portadaGenerica', { t: libro.titulo })">
      <div class="filete">
        <strong>{{ libro.titulo }}</strong>
        <span class="orla" aria-hidden="true"></span>
        <em>{{ libro.autor }}</em>
      </div>
    </div>
  </div>
</template>

<style scoped>
.portada {
  position: relative; aspect-ratio: 2 / 3; width: 100%; overflow: hidden; border-radius: 3px 8px 8px 3px;
  background: var(--piel-2);
  box-shadow: 0 1px 0 rgba(255, 255, 255, 0.06) inset, 0 18px 30px -14px rgba(0, 0, 0, 0.75);
}
/* lomo: sombra y brillo a la izquierda, como un libro de verdad */
.portada::after {
  content: ""; position: absolute; inset: 0; pointer-events: none;
  background: linear-gradient(90deg, rgba(0, 0, 0, 0.35) 0, rgba(255, 255, 255, 0.14) 2.5%, rgba(0, 0, 0, 0.12) 5%, transparent 9%);
}
img { width: 100%; height: 100%; object-fit: cover; display: block; opacity: 0; transition: opacity 0.35s ease; }
img.visible { opacity: 1; }
.tapa { height: 100%; padding: 10% 9% 10% 14%; background: linear-gradient(155deg, var(--a), var(--b)); display: flex; }
.filete {
  flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 0.7em;
  padding: 10% 8%; text-align: center; color: #ecd9a8;
  border: 1px solid rgba(214, 180, 108, 0.6); outline: 1px solid rgba(214, 180, 108, 0.3); outline-offset: 3px;
}
.filete strong { font: 500 0.95rem/1.15 var(--serif); letter-spacing: -0.005em; }
.orla { width: 26px; height: 1px; background: rgba(214, 180, 108, 0.7); }
.filete em { font: italic 400 0.72rem/1.2 var(--serif); opacity: 0.85; }
.grande .filete strong { font-size: 1.45rem; }
.grande .filete em { font-size: 0.95rem; }
</style>
