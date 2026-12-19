<template>
  <label class="checkbox" :class="{ 'is-disabled': disabled }" @click.stop>
    <input
      type="checkbox"
      :checked="modelValue"
      :disabled="disabled"
      @change="change"
    />
    <span class="checkbox-box">
      <span class="checkbox-inner"></span>
    </span>
    <span class="checkbox-label"><slot/></span>
  </label>
</template>

<script setup lang="ts">
defineProps({
  modelValue: Boolean,
  disabled: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['update:modelValue', 'click', 'onChange'])

function change($event) {
  emit('update:modelValue', $event.target.checked)
  emit('onChange', $event.target.checked)
}
</script>

<style lang="scss" scoped>
.checkbox {
  display: inline-flex;
  align-items: center;
  cursor: pointer;
  user-select: none;

  input {
    display: none;
  }

  .checkbox-box {
    position: relative;
    width: 16px;
    height: 16px;
    border: 2px solid var(--color-input-border);
    border-radius: 0.45rem;
    background-color: var(--color-input-bg);
    margin-right: 8px;
    transition: all 0.15s;

    .checkbox-inner {
      position: absolute;
      top: 3px;
      left: 3px;
      width: 10px;
      height: 10px;
      background-color: #163500;
      opacity: 0;
      transition: opacity 0.15s;
      border-radius: 0.2rem;
    }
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
    color: #606266;
  }

  &.is-disabled {
    cursor: not-allowed;
    opacity: 0.6;

    .checkbox-box {
      border-color: #e4e7ed;
      background-color: #f5f7fa;
    }
  }
}
</style>
