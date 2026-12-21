<script setup lang="ts">
import { getAppFloatingPadding } from './floating'
import { autoUpdate, computePosition, flip, offset, shift, size } from '@floating-ui/dom'
import { nextTick, onBeforeUnmount, ref, watch } from 'vue'

defineOptions({ inheritAttrs: false })
const props = withDefaults(defineProps<{ modelValue?: boolean; width?: string }>(), {
  modelValue: true,
  width: '18rem',
})
const emit = defineEmits(['update:modelValue'])
const anchor = ref<HTMLElement>()
const popup = ref<HTMLElement>()
const position = ref({ left: '0px', top: '0px', zIndex: 'var(--z-dropdown)' })
let cleanup: (() => void) | undefined

async function positionPopup() {
  const trigger = anchor.value?.previousElementSibling || anchor.value?.parentElement
  if (!trigger || !popup.value) return
  const modal = trigger.closest('.modal-root')
  const padding = getAppFloatingPadding(trigger)
  const result = await computePosition(trigger, popup.value, {
    strategy: 'fixed',
    placement: 'bottom-end',
    middleware: [
      offset(8),
      flip({ padding }),
      shift({ padding, crossAxis: true }),
      size({
        padding,
        apply: ({ availableHeight, elements }) => {
          elements.floating.style.maxHeight = `${Math.max(0, availableHeight)}px`
        },
      }),
    ],
  })
  position.value = {
    left: `${result.x}px`,
    top: `${result.y}px`,
    zIndex: modal ? String(Number(getComputedStyle(modal).zIndex) + 1) : 'var(--z-dropdown)',
  }
}
watch(
  () => props.modelValue,
  async value => {
    cleanup?.()
    cleanup = undefined
    if (!value) return
    await nextTick()
    const trigger = anchor.value?.previousElementSibling || anchor.value?.parentElement
    if (props.modelValue && trigger && popup.value) cleanup = autoUpdate(trigger, popup.value, positionPopup)
  },
  { immediate: true }
)
onBeforeUnmount(() => cleanup?.())
</script>

<template>
  <span ref="anchor" class="mini-anchor" aria-hidden="true"></span>
  <Teleport to="body">
    <div
      v-if="modelValue"
      ref="popup"
      class="mini-modal"
      v-bind="$attrs"
      :style="{ width, ...position }"
      @keydown.esc.stop.prevent="emit('update:modelValue', false)"
    >
      <slot></slot>
    </div>
  </Teleport>
</template>

<style lang="scss">
.mini-anchor {
  position: absolute;
  width: 0;
  height: 0;
}
.mini-modal {
  position: fixed;
  min-width: 12rem;
  max-width: calc(100vw - 1.5rem);
  box-sizing: border-box;
  padding: 0.85rem;
  overflow: auto;
  overscroll-behavior: contain;
  border: 1px solid var(--color-line);
  border-radius: var(--radius-control);
  background: var(--color-card-bg);
  color: var(--color-main-text);
  box-shadow: var(--shadow-pop);
}
.mini-row-title {
  margin-bottom: 0.65rem;
  font-size: 1rem;
  font-weight: 700;
}
.mini-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  min-height: 44px;
  gap: 0.75rem;
  font-size: 0.9rem;
}
.mini-row > * {
  min-width: 0;
}
</style>
