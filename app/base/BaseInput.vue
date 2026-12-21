<script setup lang="ts">
import { ref, useAttrs, watch, computed } from 'vue'
import Close from './icon/Close.vue'
import { useDisableEventListener } from '@/core/hooks/event'

defineOptions({ inheritAttrs: false })
const props = defineProps({
  modelValue: [String, Number],
  placeholder: String,
  disabled: Boolean,
  autofocus: Boolean,
  error: Boolean,
  type: {
    type: String,
    default: 'text',
  },
  clearable: {
    type: Boolean,
    default: false,
  },
  searchable: {
    type: Boolean,
    default: false,
  },
  searchLoading: {
    type: Boolean,
    default: false,
  },
  required: {
    type: Boolean,
    default: false,
  },
  maxLength: Number,
  size: {
    type: String,
    default: 'normal',
    validator: (value: string) => ['normal', 'large'].includes(value),
  },
})

const emit = defineEmits(['update:modelValue', 'input', 'change', 'focus', 'blur', 'validation', 'enter', 'search'])
const attrs = useAttrs()

const inputValue = ref(props.modelValue)
let focus = $ref(false)
let inputEl = $ref<HTMLDivElement>()
const passwordVisible = ref(false)

useDisableEventListener(() => focus)

const inputType = computed(() => {
  if (props.type === 'password') {
    return passwordVisible.value ? 'text' : 'password'
  }
  return props.type === 'code' ? 'text' : props.type
})

const togglePasswordVisibility = () => {
  passwordVisible.value = !passwordVisible.value
}

watch(
  () => props.modelValue,
  val => {
    inputValue.value = val
  }
)

const onInput = (e: Event) => {
  const target = e.target as HTMLInputElement
  inputValue.value = target.value
  emit('update:modelValue', target.value)
  emit('input', e)
  emit('change', e)
}

const onChange = (e: Event) => {
  emit('change', e)
}

const onFocus = (e: FocusEvent) => {
  focus = true
  emit('focus', e)
}

const onBlur = (e: FocusEvent) => {
  focus = false
  emit('blur', e)
}

const onEnter = (e: KeyboardEvent) => {
  emit('enter', e)
}

const clearInput = () => {
  inputValue.value = ''
  emit('update:modelValue', '')
}

const onSearch = () => {
  if (props.disabled || props.searchLoading) return
  emit('search')
}

const vFocus = {
  mounted: (el, bind) => {
    if (bind.value && window.matchMedia('(hover: hover) and (pointer: fine)').matches) {
      el.focus()
      setTimeout(() => (focus = true))
    }
  },
}
</script>

<template>
  <div
    class="base-input"
    ref="inputEl"
    :class="[attrs.class, { 'is-disabled': disabled, error: props.error, focus, [`base-input--${size}`]: true }]"
    :style="attrs.style"
  >
    <slot name="subfix"></slot>
    <!-- PreIcon slot -->
    <div v-if="$slots.preIcon" class="pre-icon">
      <slot name="preIcon"></slot>
    </div>
    <IconFluentLockClosed20Regular class="pre-icon" v-if="type === 'password'" />
    <IconFluentMail20Regular class="pre-icon" v-if="type === 'email'" />
    <IconFluentPhone20Regular class="pre-icon" v-if="type === 'tel'" />
    <IconFluentNumberSymbol20Regular class="pre-icon" v-if="type === 'code'" />

    <input
      v-bind="attrs"
      :type="inputType"
      :placeholder="placeholder"
      :disabled="disabled"
      :required="required"
      :aria-invalid="error || undefined"
      :aria-label="attrs['aria-label'] || placeholder"
      :value="inputValue"
      @input="onInput"
      @change="onChange"
      @focus="onFocus"
      @blur="onBlur"
      @keydown.enter="onEnter"
      class="inner"
      v-focus="autofocus"
      :maxlength="maxLength"
    />
    <slot name="prefix"></slot>
    <button
      v-if="clearable && inputValue && !disabled"
      type="button"
      class="input-action"
      :aria-label="$t('clear_input')"
      @click="clearInput"
    >
      <Close />
    </button>
    <button
      v-if="searchable && !disabled"
      type="button"
      class="input-action search-toggle"
      :disabled="searchLoading"
      :aria-label="$t('search')"
      @click="onSearch"
    >
      <IconFluentSearch20Regular />
    </button>
    <button
      v-if="type === 'password' && !disabled"
      type="button"
      class="input-action password-toggle"
      @click="togglePasswordVisibility"
      :aria-label="passwordVisible ? '隐藏密码' : '显示密码'"
      :aria-pressed="passwordVisible"
    >
      <IconFluentEye16Regular v-if="!passwordVisible" />
      <IconFluentEyeOff16Regular v-else />
    </button>
  </div>
</template>

<style scoped lang="scss">
.base-input {
  position: relative;
  display: inline-flex;
  box-sizing: border-box;
  width: 100%;
  min-width: 0;
  min-height: var(--control-height);
  border: 2px solid var(--color-input-border);
  border-radius: 0.85rem;
  padding: 0.25rem 0.65rem;
  transition:
    border-color 0.15s ease,
    box-shadow 0.15s ease,
    background 0.15s ease;
  align-items: center;
  background: var(--color-input-bg);

  ::placeholder {
    font-size: 0.9rem;
    color: var(--color-font-3);
  }

  &--normal {
    padding: 0.25rem 0.65rem;

    .inner {
      height: 1.65rem;
      font-size: 0.95rem;
    }
  }

  &--large {
    padding: 0.5rem 0.85rem;
    border-radius: 0.95rem;

    .inner {
      height: 2rem;
      font-size: 1rem;
    }
  }

  &.is-disabled {
    opacity: 0.6;
  }

  &.error {
    border-color: var(--color-red-strong);
    background: var(--color-red-soft);
  }

  &.focus,
  &:focus-within {
    border-color: var(--focus-ring);
    outline: 2px solid var(--focus-ring);
    outline-offset: 2px;
  }

  &:disabled {
    background-color: var(--color-third);
    cursor: not-allowed;
  }

  &.has-preicon {
    .inner {
      padding-left: 2rem;
    }
  }

  .pre-icon {
    display: flex;
    align-items: center;
    justify-content: center;
    color: var(--color-input-color);
    opacity: 0.55;
    z-index: 1;
    pointer-events: none;
    margin-right: 0.35rem;

    :deep(svg) {
      width: 1.1rem;
      height: 1.1rem;
    }
  }

  .inner {
    flex: 1;
    font-size: 1rem;
    outline: none;
    border: none;
    box-sizing: border-box;
    transition: color 0.15s ease;
    height: 1.5rem;
    color: var(--color-input-color);
    background: transparent;
    width: 100%;
    min-width: 0;
  }

  .input-action {
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    width: 2rem;
    height: 2rem;
    padding: 0;
    border: none;
    background: transparent;
    margin-left: 0.25rem;
    border-radius: 0.4rem;
    cursor: pointer;
    color: var(--color-input-color);
    opacity: 0.55;
    transition:
      opacity 0.15s ease,
      background 0.15s ease;

    &:hover {
      opacity: 1;
      background: var(--color-third);
    }

    &:disabled {
      opacity: 0.4;
      cursor: not-allowed;
    }

    :deep(svg) {
      width: 1.1rem;
      height: 1.1rem;
    }
  }
}

@media (pointer: coarse) {
  .base-input {
    padding-block: 0;

    .inner {
      min-height: 44px;
      font-size: 1rem;
    }

    .input-action {
      width: 44px;
      height: 44px;
    }
  }
}
</style>
