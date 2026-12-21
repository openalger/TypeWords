<template>
  <label :class="['radio', sizeClass, { 'is-disabled': isDisabled, 'is-checked': isChecked }]">
    <input
      type="radio"
      class="radio__input"
      :name="groupName"
      :value="value"
      :checked="isChecked"
      :disabled="isDisabled"
      @change="onClick"
    />
    <span class="radio__inner"></span>
    <span class="text-sm">
      <slot>{{ label }}</slot>
    </span>
  </label>
</template>

<script setup lang="ts">
import { inject, computed, unref } from 'vue'
import type { Ref } from 'vue'

const props = defineProps({
  value: [String, Number, Boolean],
  label: [String, Number, Boolean],
  disabled: { type: Boolean, default: false },
})

// 注入父组状态
const radioGroupValue = inject<any>('radioGroupValue', null)
const radioGroupSize = inject<Ref<string> | string>('radioGroupSize', 'default')
const radioGroupDisabled = inject<Ref<boolean> | boolean>('radioGroupDisabled', false)
const groupName = inject<string>('radioGroupName')
const updateRadioGroupValue = inject<Function>('updateRadioGroupValue', null)

const sizeClass = computed(() => `radio--${unref(radioGroupSize)}`)

// 是否禁用
const isDisabled = computed(() => props.disabled || unref(radioGroupDisabled))

// 是否选中
const isChecked = computed(() => radioGroupValue?.value === props.value)

// 选中时通知父组件
function onClick() {
  if (isDisabled.value) return
  updateRadioGroupValue?.(props.value)
}
</script>

<style scoped>
.radio {
  position: relative;
  display: inline-flex;
  align-items: center;
  min-height: 44px;
  min-width: 0;
  max-width: 100%;
  padding-inline: 0.35rem;
  cursor: pointer;
  user-select: none;
  flex-shrink: 0;

  &.is-disabled {
    cursor: not-allowed;
    opacity: 0.6;
  }

  .radio__input {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    margin: 0;
    opacity: 0;
    cursor: inherit;
  }

  .radio__input:focus-visible + .radio__inner {
    outline: 2px solid var(--focus-ring);
    outline-offset: 3px;
  }

  .radio__inner {
    width: 16px;
    height: 16px;
    border-radius: 50%;
    display: inline-block;
    margin-right: 6px;
    position: relative;
    box-sizing: border-box;
    flex-shrink: 0;
    background: var(--color-input-bg);
    border: 2px solid var(--color-input-border);

    &::after {
      content: '';
      position: absolute;
      top: 50%;
      left: 50%;
      width: 5px;
      height: 5px;
      background-color: var(--color-accent-ink);
      border-radius: 50%;
      transform: translate(-50%, -50%) scale(0);
      transition: transform 0.2s ease-in-out;
    }
  }

  &.is-checked {
    .radio__inner {
      background-color: var(--color-accent);
      border-color: var(--color-accent);
    }

    .radio__label {
      color: var(--color-accent-strong);
    }

    .radio__inner::after {
      background-color: var(--color-accent-ink);
      transform: translate(-50%, -50%) scale(1);
    }
  }
}

.radio--small {
  .radio__inner {
    width: 14px;
    height: 14px;
  }
}

.radio--large {
  .radio__inner {
    width: 20px;
    height: 20px;
  }
}
</style>
