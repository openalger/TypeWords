<script setup lang="ts">
import Tooltip from './Tooltip.vue'

defineProps<{
  title?: string
  disabled?: boolean
  active?: boolean
  noBg?: boolean
}>()

const emit = defineEmits(['click'])
</script>

<template>
  <Tooltip :title="title">
    <div
      v-bind="$attrs"
      @click="e => !disabled && emit('click', e)"
      class="icon-wrapper"
      :class="{ disabled, noBg, active }"
    >
      <slot />
    </div>
  </Tooltip>
</template>

<style scoped lang="scss">
$w: 1.25rem;
.icon-wrapper {
  cursor: pointer;
  width: 2.2rem;
  height: 2.2rem;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border-radius: 0.75rem;
  background: transparent;
  transition:
    background 0.15s ease,
    color 0.15s ease;

  &:hover:not(.disabled, .noBg) {
    background: var(--color-third);
  }

  &.disabled {
    cursor: not-allowed;
    opacity: 0.3;
  }

  &.active {
    background: var(--color-accent-soft);
    color: var(--color-accent-strong);
  }

  :deep(svg) {
    width: $w;
    height: $w;
  }
}
</style>
