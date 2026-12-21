<script setup lang="ts">
import type { ButtonProps } from './types.ts'
import BaseButton from './BaseButton.vue'
import { computed, useAttrs } from 'vue'

/** 声明 props：编辑器有提示；与 attrs 合并后再传给子组件（仅 v-bind="$attrs" 拿不到已声明的 props） */
defineOptions({ inheritAttrs: false })

const props = defineProps<ButtonProps & { accept: string }>()
const attrs = useAttrs()

const buttonBind = computed(() => ({
  ...attrs,
  ...props,
}))

type Emits = {
  change: [e: Element]
}
const emit = defineEmits<Emits>()

const onChange = e => {
  emit('change', e)
  // 这里触发了之后，需要重置一下Input，不然再次点击选同一个文件，不会触发事件
  if (e && e.target) {
    e.target.value = ''
  }
}
</script>
<template>
  <div class="upload-button" :class="attrs.class" :style="attrs.style">
    <BaseButton v-bind="buttonBind" size="large" tabindex="-1" aria-hidden="true"><slot></slot></BaseButton>
    <input
      type="file"
      class="file-input"
      :disabled="buttonBind.disabled || buttonBind.loading"
      :aria-label="attrs['aria-label'] || 'Choose file'"
      :accept="accept"
      @change="onChange"
    />
  </div>
</template>

<style scoped>
.upload-button {
  display: inline-flex;
  position: relative;
  min-width: 0;
  max-width: 100%;
}
.upload-button:focus-within {
  outline: 2px solid var(--focus-ring);
  outline-offset: 3px;
  border-radius: var(--radius-control);
}
.file-input {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  opacity: 0;
  cursor: pointer;
}
.file-input:disabled {
  cursor: not-allowed;
}
</style>
