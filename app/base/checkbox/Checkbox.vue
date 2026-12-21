<template>
  <label class="checkbox" :class="{ 'is-disabled': disabled }" @click.stop>
    <input type="checkbox" :checked="modelValue" :disabled="disabled" @change="change" />
    <span class="checkbox-box">
      <span class="checkbox-inner"></span>
    </span>
    <span class="checkbox-label"><slot /></span>
  </label>
</template>

<script setup lang="ts">
defineProps({
  modelValue: Boolean,
  disabled: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['update:modelValue', 'click', 'onChange'])

function change($event) {
  emit('update:modelValue', $event.target.checked)
  emit('onChange', $event.target.checked)
}
</script>

<style lang="scss" scoped>
.checkbox {
  position: relative;
  display: inline-flex;
  align-items: center;
  min-width: 44px;
  min-height: 44px;
  max-width: 100%;
  cursor: pointer;
  user-select: none;

  input {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    margin: 0;
    opacity: 0;
    cursor: inherit;
  }

  .checkbox-box {
    position: relative;
    width: 16px;
    height: 16px;
    border: 2px solid var(--color-input-border);
    border-radius: 0.45rem;
    background-color: var(--color-input-bg);
    margin-right: 8px;
    flex-shrink: 0;
    transition: background-color 0.15s;

    .checkbox-inner {
      position: absolute;
      top: 3px;
      left: 3px;
      width: 10px;
      height: 10px;
      background-color: var(--color-accent-ink);
      opacity: 0;
      transition: opacity 0.15s;
      border-radius: 0.2rem;
    }
  }

  input:focus-visible + .checkbox-box {
    outline: 2px solid var(--focus-ring);
    outline-offset: 3px;
  }

  input:checked + .checkbox-box {
    border-color: var(--color-accent);
    background: var(--color-accent);
  }

  input:checked + .checkbox-box .checkbox-inner {
    opacity: 1;
  }

  &:hover .checkbox-box {
    border-color: var(--color-accent);
  }

  .checkbox-label {
    font-size: 14px;
    color: var(--color-main-text);
  }

  &.is-disabled {
    cursor: not-allowed;
    opacity: 0.6;

    .checkbox-box {
      border-color: var(--color-line);
      background-color: var(--color-third);
    }
  }
}
</style>
