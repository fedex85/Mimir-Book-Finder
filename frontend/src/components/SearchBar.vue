<script setup>
import { ref, watch } from "vue";
import { t } from "../i18n.js";

const props = defineProps({ modelValue: { type: String, default: "" }, cargando: Boolean });
const emit = defineEmits(["update:modelValue", "search", "reset"]);

const texto = ref(props.modelValue);
watch(() => props.modelValue, (v) => (texto.value = v));

function enviar() {
  const limpio = texto.value.trim();
  if (!limpio) return;
  emit("update:modelValue", limpio);
  emit("search", limpio);
}
function limpiar() {
  texto.value = "";
  emit("update:modelValue", "");
  emit("reset");
}
</script>

<template>
  <form class="busqueda" role="search" @submit.prevent="enviar">
    <svg class="lupa" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="11" cy="11" r="7" /><path d="M20 20l-3.5-3.5" /></svg>
    <label for="q" class="sr-only">{{ t("buscarLibros") }}</label>
    <input id="q" v-model="texto" type="text" maxlength="299" autocomplete="off" :placeholder="t('placeholder')" />
    <button v-if="texto" type="button" class="limpiar" :aria-label="t('limpiar')" @click="limpiar">
      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" /></svg>
    </button>
    <button type="submit" class="buscar" :disabled="cargando || !texto.trim()">{{ t("buscar") }}</button>
  </form>
</template>

<style scoped>
.busqueda {
  display: flex; align-items: center; gap: 0.3rem; padding: 0.35rem 0.35rem 0.35rem 1.1rem;
  background: rgba(242, 234, 216, 0.06); border: 1px solid var(--piel-3); border-radius: 999px;
  backdrop-filter: blur(6px); transition: border-color 0.15s, background 0.15s;
}
.busqueda:hover { border-color: #33506b; }
.busqueda:focus-within { border-color: var(--oro); background: rgba(242, 234, 216, 0.09); }
.lupa { color: var(--niebla); flex: none; }
input { flex: 1; min-width: 0; padding: 0.75rem 0.5rem; border: none; background: transparent; color: var(--marfil); font-size: 1.08rem; }
input:focus { outline: none; }
input::placeholder { color: var(--niebla); }
.limpiar { width: 44px; height: 44px; flex: none; display: grid; place-items: center; border: none; border-radius: 50%; background: none; color: var(--niebla); cursor: pointer; }
.limpiar:hover { color: var(--marfil); background: var(--piel-3); }
.buscar {
  min-height: 48px; padding: 0 1.5rem; flex: none; border: none; border-radius: 999px; cursor: pointer;
  background: var(--oro); color: var(--piel); font-size: 1rem; font-weight: 600;
  transition: background 0.15s, transform 0.15s var(--suave);
}
.buscar:hover:not(:disabled) { background: #e3c482; }
.buscar:active:not(:disabled) { transform: scale(0.97); }
.buscar:disabled { opacity: 0.4; cursor: not-allowed; }
@media (max-width: 480px) { .lupa { display: none; } .buscar { padding: 0 1.1rem; } }
</style>
