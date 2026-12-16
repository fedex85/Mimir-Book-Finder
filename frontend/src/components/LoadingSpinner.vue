<script setup>
import { t } from "../i18n.js";
</script>

<template>
  <div class="carga" role="status" aria-live="polite">
    <div class="lomos" aria-hidden="true"><span></span><span></span><span></span><span></span><span></span></div>
    <p>{{ t("cargando") }}</p>
  </div>
</template>

<style scoped>
.carga { display: grid; justify-items: center; gap: 1rem; padding: 4rem 0; color: var(--niebla); }
.lomos { display: flex; align-items: flex-end; gap: 5px; height: 44px; }
.lomos span { width: 9px; height: 100%; border-radius: 2px; background: var(--piel-3); animation: lomo 1s var(--suave) infinite alternate; }
.lomos span:nth-child(2) { animation-delay: 0.12s; height: 80%; }
.lomos span:nth-child(3) { animation-delay: 0.24s; }
.lomos span:nth-child(4) { animation-delay: 0.36s; height: 70%; }
.lomos span:nth-child(5) { animation-delay: 0.48s; height: 90%; }
@keyframes lomo { to { background: var(--oro); transform: translateY(-6px); } }
p { margin: 0; }
</style>
