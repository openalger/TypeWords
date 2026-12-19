<script setup lang="ts">
import type { Dict } from '@/core/types'
import Book from '@/components/Book.vue'

defineProps<{
  list?: Partial<Dict>[]
  selectId?: string
  quantifier?: string
}>()

const emit = defineEmits<{
  selectDict: [val: { dict: any; index: number }]
  del: [val: { dict: any; index: number }]
  detail: []
  add: []
}>()
</script>

<template>
  <div class="dict-grid">
    <Book
      v-for="(dict, index) in list"
      :is-add="false"
      @click="emit('selectDict', { dict, index })"
      :quantifier="quantifier"
      :item="dict"
    />
  </div>
</template>

<style scoped lang="scss">
.dict-grid {
  --book-width: 100%;
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(8rem, 1fr));
  gap: 1rem 0.9rem;
}

@media (max-width: 768px) {
  .dict-grid {
    grid-template-columns: repeat(auto-fill, minmax(6.2rem, 1fr));
    gap: 0.8rem 0.6rem;
  }
}

@media (max-width: 480px) {
  .dict-grid {
    grid-template-columns: repeat(auto-fill, minmax(5.4rem, 1fr));
    gap: 0.7rem 0.5rem;
  }
}
</style>
