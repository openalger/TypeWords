<script setup lang="ts">
import { watch } from 'vue'
import type { DictResource } from '@/core/types'
import DictList from './DictList.vue'

const props = defineProps<{
  category: string
  groupByTag: any
  selectId: string
  quantifier?: string
}>()
const emit = defineEmits<{
  selectDict: [val: { dict: DictResource; index: number }]
  detail: []
}>()
const tagList = $computed(() => Object.keys(props.groupByTag))
let currentTag = $ref(tagList[0])
let list = $computed(() => {
  return props.groupByTag[currentTag]
})

watch(
  () => props.groupByTag,
  () => {
    currentTag = tagList[0]
  }
)
</script>

<template>
  <div class="dict-group">
    <div class="group-head">
      <div class="category">{{ category }}</div>
      <div class="tags">
        <button
          class="tag"
          type="button"
          :class="i === currentTag && 'active'"
          :aria-pressed="i === currentTag"
          @click="currentTag = i"
          v-for="i in Object.keys(groupByTag)"
          :key="i"
        >
          {{ i }}
        </button>
      </div>
    </div>

    <DictList @selectDict="e => emit('selectDict', e)" :list="list" :select-id="selectId" :quantifier="quantifier" />
  </div>
</template>

<style scoped lang="scss">
.dict-group {
  margin-bottom: 1.6rem;
}

.group-head {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  flex-wrap: wrap;
}

.category {
  font-size: 1rem;
  font-weight: 700;
  letter-spacing: -0.01em;
  color: var(--color-main-text);
  flex-shrink: 0;
}

.tags {
  display: flex;
  flex-wrap: wrap;
  gap: 0.4rem;
  margin: 0.25rem 0;

  .tag {
    color: var(--color-sub-text);
    cursor: pointer;
    padding: 0.35rem 0.85rem;
    min-height: 44px;
    white-space: nowrap;
    border-radius: 999px;
    border: 1px solid transparent;
    background: var(--color-third);
    font-size: 0.82rem;
    font-weight: 500;
    line-height: 1.4;
    transition:
      background 0.15s ease,
      color 0.15s ease,
      border-color 0.15s ease;

    &:hover {
      color: var(--color-accent-strong);
      border-color: var(--color-accent-soft);
    }

    &.active {
      color: var(--color-accent-strong);
      background: var(--color-accent-soft);
      border-color: var(--color-accent-strong);
      font-weight: 800;
    }
  }
}

@media (max-width: 768px) {
  .dict-group {
    margin-bottom: 1.25rem;
  }

  .group-head {
    flex-direction: column;
    align-items: flex-start;
    gap: 0.45rem;
  }

  .category {
    font-size: 0.95rem;
  }

  .tags {
    margin: 0;
    gap: 0.35rem;

    .tag {
      padding: 0.45rem 0.85rem;
      font-size: 0.82rem;
      min-height: 44px;
      display: inline-flex;
      align-items: center;
    }
  }
}
</style>
