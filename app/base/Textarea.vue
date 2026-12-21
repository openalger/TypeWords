<template>
  <div class="inline-flex w-full relative min-w-0" :class="[attrs.class, disabled && 'disabled']" :style="attrs.style">
    <textarea
      ref="textareaRef"
      v-bind="attrs"
      :aria-label="attrs['aria-label'] || placeholder"
      v-model="innerValue"
      :placeholder="placeholder"
      :maxlength="maxlength"
      :rows="rows"
      :disabled="disabled"
      :style="textareaStyle"
      v-focus="autofocus"
      class="textarea-control"
      :class="{ 'has-counter': showWordLimit && maxlength }"
      @input="handleInput"
      @focus="onFocus"
      @blur="onBlur"
    />
    <!-- 字数统计 -->
    <span v-if="showWordLimit && maxlength" class="absolute bottom-1 right-2 text-xs text-gray-400 select-none">
      {{ innerValue.length }} / {{ maxlength }}
    </span>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, computed, nextTick, useAttrs } from 'vue'
import { useDisableEventListener } from '@/core/hooks/event'

defineOptions({ inheritAttrs: false })
const attrs = useAttrs()

const props = defineProps<{
  modelValue: string
  placeholder?: string
  maxlength?: number
  rows?: number
  autosize: boolean | { minRows?: number; maxRows?: number }
  showWordLimit?: boolean
  disabled?: boolean
  autofocus?: boolean
}>()

const emit = defineEmits(['update:modelValue', 'focus', 'blur'])

const innerValue = ref(props.modelValue ?? '')
watch(
  () => props.modelValue,
  v => (innerValue.value = v ?? '')
)

const textareaRef = ref<HTMLTextAreaElement>()

// 聚焦时禁用练习键盘事件监听，参照 BaseInput.vue 的处理方式
const focus = ref(false)
useDisableEventListener(focus)

const onFocus = (e: FocusEvent) => {
  focus.value = true
  emit('focus', e)
}

const onBlur = (e: FocusEvent) => {
  focus.value = false
  emit('blur', e)
}

// 样式（用于控制高度）
const textareaStyle = computed(() => {
  return props.autosize ? { height: 'auto' } : {}
})

// 输入处理
const handleInput = (e: Event) => {
  const val = (e.target as HTMLTextAreaElement).value
  innerValue.value = val
  emit('update:modelValue', val)
  if (props.autosize) nextTick(resizeTextarea)
}

// 自动调整高度
const resizeTextarea = () => {
  if (!textareaRef.value) return
  const el = textareaRef.value
  el.style.height = 'auto'
  let height = el.scrollHeight
  let overflow = 'hidden'

  if (typeof props.autosize === 'object') {
    const { minRows, maxRows } = props.autosize
    const lineHeight = 24 // 行高约等于 24px
    if (minRows) height = Math.max(height, minRows * lineHeight)
    if (maxRows) {
      const maxHeight = maxRows * lineHeight
      if (height > maxHeight) {
        height = maxHeight
        overflow = 'auto' // 超出时允许滚动
      }
    }
  }

  el.style.height = height + 'px'
  el.style.overflowY = overflow
}

watch(
  innerValue,
  () => {
    if (props.autosize) nextTick(resizeTextarea)
  },
  { immediate: true }
)

const vFocus = {
  mounted: (el, bind) => {
    if (bind.value && window.matchMedia('(hover: hover) and (pointer: fine)').matches) {
      el.focus()
      setTimeout(() => (focus.value = true))
    }
  },
}
</script>
<style scoped lang="scss">
.disabled {
  opacity: 0.5;
  textarea {
    cursor: not-allowed !important;
  }
}

.textarea-control {
  width: 100%;
  min-width: 0;
  min-height: 6rem;
  box-sizing: border-box;
  padding: 0.65rem 0.75rem;
  border: 2px solid var(--color-input-border);
  border-radius: var(--radius-control);
  resize: vertical;
  font-family: var(--font-family);
  font-size: 1rem;
  line-height: 1.5;
  color: var(--color-input-color);
  background: var(--color-input-bg);

  &:focus-visible {
    outline: 2px solid var(--focus-ring);
    outline-offset: 2px;
  }
  &.has-counter {
    padding-bottom: 1.75rem;
  }
}
</style>
