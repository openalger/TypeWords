<template>
  <div class="flex flex-wrap gap-2 min-w-0" role="radiogroup" v-bind="$attrs">
    <slot />
  </div>
</template>

<script setup lang="ts">
import { computed, provide, ref, useId, watch } from 'vue'

const props = defineProps({
  modelValue: [String, Number, Boolean],
  disabled: { type: Boolean, default: false },
  size: { type: String, default: 'default' }, // small / default / large
})

const emit = defineEmits(['update:modelValue'])

const groupValue = ref(props.modelValue)

// 提供给子组件
provide('radioGroupName', useId())
provide(
  'radioGroupSize',
  computed(() => props.size)
)
provide('radioGroupValue', groupValue)
provide(
  'radioGroupDisabled',
  computed(() => props.disabled)
)
provide('updateRadioGroupValue', (val: string | number | boolean) => {
  if (props.disabled) return
  // groupValue.value = val
  emit('update:modelValue', val)
})

// 外部 v-model 更新同步
watch(
  () => props.modelValue,
  val => {
    groupValue.value = val
  }
)
</script>
