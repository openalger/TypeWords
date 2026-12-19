<script setup lang="ts">
import Tooltip from './Tooltip.vue'
import type { ButtonProps } from './types.ts'

withDefaults(defineProps<ButtonProps>(), {
  type: 'primary',
  size: 'normal',
})

defineEmits(['click'])
</script>

<template>
  <Tooltip :disabled="!keyboard" :title="`${keyboard}`">
    <div
      class="base-button"
      v-bind="$attrs"
      @click="e => !disabled && !loading && $emit('click', e)"
      :class="[active && 'active', size, type, (disabled || loading) && 'disabled']"
    >
      <span :style="{ opacity: loading ? 0 : 1 }"><slot></slot></span>
      <IconEosIconsLoading v-if="loading" class="loading" width="18" :color="type === 'info' ? '#000000' : '#ffffff'" />
    </div>
  </Tooltip>
</template>

<style>
:root {
  --btn-primary: #58cc02;
  --btn-primary-disabled: #d7ddd2;
  --btn-primary-hover: #63d80b;
  --btn-primary-shadow: #46a302;
  --btn-info: #ffffff;
  --btn-info-hover: #f4f7f0;
  --btn-info-shadow: #d8e0d2;
  --btn-orange: #ffc800;
  --btn-orange-hover: #ffd426;
  --btn-orange-shadow: #e0a800;
}

html.dark {
  --btn-primary: #58cc02;
  --btn-primary-disabled: #354238;
  --btn-primary-hover: #6adb2e;
  --btn-primary-shadow: #3b8f00;
  --btn-info: #222a26;
  --btn-info-hover: #2b3530;
  --btn-info-shadow: #121614;
  --btn-orange: #ffc800;
  --btn-orange-hover: #ffd84d;
  --btn-orange-shadow: #c99400;
}
</style>

<style scoped lang="scss">
.base-button {
  position: relative;
  cursor: pointer;
  box-sizing: border-box;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  outline: none;
  text-align: center;
  transition:
    transform 0.08s ease,
    background 0.15s ease,
    border-color 0.15s ease,
    color 0.15s ease;
  user-select: none;
  vertical-align: middle;
  white-space: nowrap;
  border-radius: 0.9rem;
  border: 2px solid transparent;
  border-bottom-width: 4px;
  padding: 0 1rem;
  font-family: var(--font-display);
  font-size: 0.9rem;
  font-weight: 800;
  height: 2.45rem;
  color: var(--color-main-text);

  &:focus-visible {
    outline: 3px solid var(--color-accent-ring);
    outline-offset: 2px;
  }

  & + .base-button {
    margin-left: 1rem;
  }

  &.disabled {
    cursor: not-allowed;
    user-select: none;
    pointer-events: none;
    opacity: 0.65;
  }

  .loading {
    position: absolute;
  }

  &.small {
    border-radius: 0.75rem;
    border-bottom-width: 3px;
    padding: 0 0.75rem;
    height: 2rem;
    font-size: 0.8rem;
  }

  &.large {
    padding: 0 1.4rem;
    height: 3rem;
    font-size: 0.98rem;
    border-radius: 1rem;
  }

  & > span {
    line-height: 1;
    transform: translateY(-1px);

    :deep(a) {
      color: inherit;
    }
  }

  &.primary {
    background: var(--btn-primary);
    color: #163500;
    border-color: transparent;
    border-bottom-color: var(--btn-primary-shadow);

    &.disabled {
      opacity: 1;
      background: var(--btn-primary-disabled);
      color: var(--color-sub-text);
      border-bottom-color: var(--color-line);
    }

    &:hover:not(.disabled) {
      background: var(--btn-primary-hover);
      transform: translateY(-1px);
    }

    &:active:not(.disabled) {
      transform: translateY(2px);
      border-bottom-width: 2px;
    }
  }

  &.info {
    background: var(--btn-info);
    border-color: var(--color-line);
    border-bottom-color: var(--btn-info-shadow);
    color: var(--color-main-text);

    &:hover:not(.disabled) {
      background: var(--btn-info-hover);
    }

    &:active:not(.disabled) {
      transform: translateY(2px);
      border-bottom-width: 2px;
    }
  }

  &.text {
    border-color: var(--color-line);
    border-bottom-color: var(--btn-info-shadow);
    color: var(--color-main-text);
    background: transparent;

    &:hover:not(.disabled) {
      background: var(--btn-info-hover);
    }
  }

  &.orange {
    background: var(--btn-orange);
    color: #3d2c00;
    border-color: transparent;
    border-bottom-color: var(--btn-orange-shadow);

    &:hover:not(.disabled) {
      background: var(--btn-orange-hover);
      transform: translateY(-1px);
    }

    &:active:not(.disabled) {
      transform: translateY(2px);
      border-bottom-width: 2px;
    }
  }

  &.active {
    opacity: 0.4;
  }
}
</style>
