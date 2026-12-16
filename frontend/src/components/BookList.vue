<script setup>
import BookCard from "./BookCard.vue";
defineProps({ libros: { type: Array, required: true } });
defineEmits(["detalle"]);
</script>

<template>
  <ul class="rejilla">
    <li v-for="libro in libros" :key="libro.id"><BookCard :libro="libro" @detalle="$emit('detalle', $event)" /></li>
  </ul>
</template>

<style scoped>
.rejilla {
  list-style: none; margin: 0; padding: 0; display: grid; gap: 2.6rem 1.6rem;
  grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
}
@media (min-width: 720px) { .rejilla { grid-template-columns: repeat(auto-fill, minmax(168px, 1fr)); gap: 3rem 2rem; } }
</style>
