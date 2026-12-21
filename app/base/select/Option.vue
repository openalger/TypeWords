<script setup lang="ts">
import { computed, inject } from 'vue'
import type { Ref } from 'vue'

const props = defineProps<{ label: string; value: any; disabled?: boolean }>()
const selectedValue = inject<Ref<any>>('selectValue')!
const select = inject<(value: any, label: string) => void>('selectHandler')!
const isSelected = computed(() => selectedValue.value === props.value)
function onClick(event: MouseEvent) {
  if (props.disabled || (event.target as HTMLElement).closest('button')) return
  select(props.value, props.label)
}
function onKeydown(event: KeyboardEvent) {
  if (event.target !== event.currentTarget || props.disabled) return
  if (event.key === 'Enter' || event.key === ' ') {
    event.preventDefault()
    event.stopPropagation()
    select(props.value, props.label)
  }
}
</script>

<template>
  <div
    class="option"
    role="option"
    tabindex="-1"
    :aria-selected="isSelected"
    :aria-disabled="disabled || undefined"
    :class="{ 'is-selected': isSelected, 'is-disabled': disabled }"
    @click="onClick"
    @keydown="onKeydown"
    :title="label"
  >
    <slot
      ><span class="option__label">{{ label }}</span></slot
    >
  </div>
</template>

<style scoped lang="scss">
.option {
  display: flex;
  align-items: center;
  min-width: 0;
  min-height: 44px;
  padding: 0.4rem 0.6rem;
  box-sizing: border-box;
  border-radius: 0.5rem;
  cursor: pointer;
}
.option:hover:not(.is-disabled),
.option.is-selected {
  background: var(--color-accent-soft);
  color: var(--color-accent-strong);
}
.option.is-selected {
  font-weight: 700;
}
.option.is-disabled {
  opacity: 0.55;
  cursor: not-allowed;
}
.option__label {
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
</style>
