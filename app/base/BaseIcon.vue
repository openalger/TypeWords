<script setup lang="ts">
import Tooltip from './Tooltip.vue'

defineProps<{
  title?: string
  disabled?: boolean
  active?: boolean
  noBg?: boolean
}>()

defineOptions({ inheritAttrs: false })
const emit = defineEmits(['click'])
</script>

<template>
  <Tooltip :title="title">
    <button
      type="button"
      v-bind="$attrs"
      :aria-label="title || $attrs['aria-label']"
      :disabled="disabled"
      @click="e => emit('click', e)"
      class="icon-wrapper"
      :class="{ disabled, noBg, active }"
    >
      <slot />
    </button>
  </Tooltip>
</template>

<style scoped lang="scss">
$w: 1.25rem;
.icon-wrapper {
  cursor: pointer;
  width: var(--control-height);
  height: var(--control-height);
  flex-shrink: 0;
  box-sizing: border-box;
  padding: 0;
  border: none;
  color: var(--color-main-text);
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

  &:focus-visible {
    outline: 2px solid var(--focus-ring);
    outline-offset: 3px;
  }

  &:active:not(:disabled) {
    background: var(--color-accent-soft);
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
