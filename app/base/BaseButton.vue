<script setup lang="ts">
import Tooltip from './Tooltip.vue'
import type { ButtonProps } from './types.ts'

defineOptions({ inheritAttrs: false })
withDefaults(defineProps<ButtonProps>(), {
  type: 'primary',
  size: 'normal',
  nativeType: 'button',
})
defineEmits(['click'])
</script>

<template>
  <Tooltip :disabled="!keyboard" :title="keyboard">
    <button
      :type="nativeType"
      class="base-button"
      v-bind="$attrs"
      :disabled="disabled || loading"
      :aria-busy="loading || undefined"
      :class="[size, type, { active, disabled: disabled || loading }]"
      @click="e => $emit('click', e)"
    >
      <span :style="{ opacity: loading ? 0 : 1 }"><slot></slot></span>
      <IconEosIconsLoading v-if="loading" class="loading" width="18" aria-hidden="true" />
    </button>
  </Tooltip>
</template>

<style scoped lang="scss">
.base-button {
  position: relative;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  box-sizing: border-box;
  min-width: 0;
  max-width: 100%;
  height: var(--control-height);
  padding: 0 1rem;
  border: 2px solid transparent;
  border-bottom-width: 3px;
  border-radius: var(--radius-control);
  color: var(--color-main-text);
  font-family: var(--font-display);
  font-size: 0.9rem;
  font-weight: 700;
  text-align: center;
  white-space: nowrap;
  vertical-align: middle;
  user-select: none;
  cursor: pointer;
  transition:
    transform 100ms ease-out,
    background-color 150ms ease-out,
    border-color 150ms ease-out;

  &:focus-visible {
    outline: 2px solid var(--focus-ring);
    outline-offset: 3px;
  }

  &:active:not(:disabled) {
    transform: translateY(1px);
  }

  &.disabled {
    cursor: not-allowed;
    opacity: 0.6;
  }

  .loading {
    position: absolute;
    color: currentColor;
  }

  &.small {
    height: 2.25rem;
    padding-inline: 0.75rem;
    font-size: 0.85rem;
  }

  &.large {
    height: 3rem;
    padding-inline: 1.25rem;
    font-size: 1rem;
  }

  & > span {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    min-width: 0;
    line-height: 1.25;

    :deep(a) {
      color: inherit;
    }
  }

  &.primary {
    background: var(--btn-primary);
    color: var(--color-accent-ink);
    border-bottom-color: var(--btn-primary-shadow);

    &.disabled {
      opacity: 1;
      background: var(--btn-primary-disabled);
      color: var(--color-sub-text);
      border-bottom-color: var(--color-line);
    }
  }

  &.info,
  &.text {
    background: var(--btn-info);
    border-color: var(--color-line);
    border-bottom-color: var(--btn-info-shadow);
  }

  &.text {
    background: transparent;
  }

  &.orange {
    background: var(--btn-orange);
    color: var(--color-warning-ink);
    border-bottom-color: var(--btn-orange-shadow);
  }

  &.active:not(:disabled) {
    border-color: var(--color-accent-strong);
  }
}

@media (hover: hover) and (pointer: fine) {
  .base-button:not(:disabled) {
    &.primary:hover {
      background: var(--btn-primary-hover);
    }
    &.info:hover,
    &.text:hover {
      background: var(--btn-info-hover);
    }
    &.orange:hover {
      background: var(--btn-orange-hover);
    }
  }
}

@media (pointer: coarse) {
  .base-button.small {
    min-height: 44px;
  }
}
</style>
