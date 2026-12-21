<script setup lang="ts">
import { getAppFloatingPadding } from '../floating'
import { autoUpdate, computePosition, flip, offset, shift, size } from '@floating-ui/dom'
import { computed, nextTick, onBeforeUnmount, provide, ref, useSlots, watch } from 'vue'
import type { VNode } from 'vue'
import OptionItem from './Option.vue'

interface Option {
  label: string
  value: any
  disabled?: boolean
}
const props = defineProps<{
  modelValue: any
  id?: string
  placeholder?: string
  disabled?: boolean
  options?: Option[]
}>()
const emit = defineEmits(['update:modelValue', 'toggle'])
const slots = useSlots()
const isOpen = ref(false)
const trigger = ref<HTMLButtonElement>()
const dropdown = ref<HTMLDivElement>()
const position = ref({ left: '0px', top: '0px', zIndex: 'var(--z-dropdown)' })
let cleanup: (() => void) | undefined

function findSlotOption(nodes: VNode[]): Option | undefined {
  for (const node of nodes) {
    if (node.props && node.props.value === props.modelValue) return node.props as unknown as Option
    if (Array.isArray(node.children)) {
      const match = findSlotOption(node.children as VNode[])
      if (match) return match
    }
  }
}
function displayValue() {
  return (
    props.options?.find(option => option.value === props.modelValue)?.label ||
    findSlotOption(slots.default?.() || [])?.label ||
    props.placeholder ||
    '请选择'
  )
}
function close(restoreFocus = false) {
  if (!isOpen.value) return
  isOpen.value = false
  emit('toggle', false)
  if (restoreFocus) trigger.value?.focus({ preventScroll: true })
}
function open() {
  if (props.disabled || isOpen.value) return
  isOpen.value = true
  emit('toggle', true)
}
function onOutside(event: Event) {
  if (!trigger.value?.contains(event.target as Node) && !dropdown.value?.contains(event.target as Node)) close()
}
async function updatePosition() {
  if (!trigger.value || !dropdown.value) return
  const modal = trigger.value.closest('.modal-root')
  const padding = getAppFloatingPadding(trigger.value)
  const result = await computePosition(trigger.value, dropdown.value, {
    strategy: 'fixed',
    placement: 'bottom-start',
    middleware: [
      offset(6),
      flip({ padding }),
      shift({ padding, crossAxis: true }),
      size({
        padding,
        apply: ({ availableHeight, availableWidth, rects, elements }) => {
          elements.floating.style.maxHeight = `${Math.max(0, Math.min(320, availableHeight))}px`
          elements.floating.style.minWidth = `${Math.min(rects.reference.width, availableWidth)}px`
          elements.floating.style.maxWidth = `${Math.max(0, availableWidth)}px`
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
function onKeydown(event: KeyboardEvent) {
  if (event.key === 'Escape') {
    event.preventDefault()
    event.stopPropagation()
    close(true)
    return
  }
  if (!['ArrowDown', 'ArrowUp', 'Home', 'End'].includes(event.key)) return
  event.preventDefault()
  const options = Array.from(
    dropdown.value?.querySelectorAll<HTMLElement>('[role="option"]:not([aria-disabled="true"])') || []
  )
  const current = options.indexOf((event.target as HTMLElement).closest('[role="option"]') as HTMLElement)
  const index =
    event.key === 'Home'
      ? 0
      : event.key === 'End'
        ? options.length - 1
        : event.key === 'ArrowDown'
          ? (current + 1) % options.length
          : (current - 1 + options.length) % options.length
  options[index]?.focus()
}
provide(
  'selectValue',
  computed(() => props.modelValue)
)
provide('selectHandler', (value: any) => {
  emit('update:modelValue', value)
  close(true)
})
watch(isOpen, async value => {
  cleanup?.()
  cleanup = undefined
  document.removeEventListener('pointerdown', onOutside)
  document.removeEventListener('focusin', onOutside)
  if (!value) return
  await nextTick()
  if (!isOpen.value || !trigger.value || !dropdown.value) return
  cleanup = autoUpdate(trigger.value, dropdown.value, updatePosition)
  document.addEventListener('pointerdown', onOutside)
  document.addEventListener('focusin', onOutside)
  const selected = dropdown.value.querySelector<HTMLElement>('[aria-selected="true"]:not([aria-disabled="true"])')
  ;(selected || dropdown.value.querySelector<HTMLElement>('[role="option"]:not([aria-disabled="true"])'))?.focus()
})
watch(
  () => props.disabled,
  value => {
    if (value) close()
  }
)
onBeforeUnmount(() => {
  cleanup?.()
  document.removeEventListener('pointerdown', onOutside)
  document.removeEventListener('focusin', onOutside)
})
</script>

<template>
  <div class="select">
    <button
      ref="trigger"
      :id="id"
      type="button"
      class="select__wrapper"
      :class="{ active: isOpen }"
      :disabled="disabled"
      :aria-label="$attrs['aria-label'] || placeholder || displayValue()"
      aria-haspopup="listbox"
      :aria-expanded="isOpen"
      @click="isOpen ? close() : open()"
      @keydown.down.prevent="open"
      @keydown.up.prevent="open"
      @keydown.esc.prevent="close(true)"
    >
      <span class="select__label">{{ displayValue() }}</span>
      <IconFluentChevronDown20Regular
        class="select__arrow"
        :class="{ 'is-reverse': isOpen }"
        width="16"
        aria-hidden="true"
      />
    </button>
    <Teleport to="body">
      <div v-if="isOpen" ref="dropdown" class="select__dropdown" role="listbox" :style="position" @keydown="onKeydown">
        <slot v-if="$slots.default"></slot>
        <OptionItem
          v-else
          v-for="option in options"
          :key="option.value"
          :label="option.label"
          :value="option.value"
          :disabled="option.disabled"
        />
      </div>
    </Teleport>
  </div>
</template>

<style scoped lang="scss">
.select {
  position: relative;
  width: 100%;
  min-width: 0;
  max-width: 100%;
}
.select__wrapper {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
  width: 100%;
  min-width: 0;
  min-height: var(--control-height);
  padding: 0.5rem 0.7rem;
  box-sizing: border-box;
  border: 2px solid var(--color-input-border);
  border-radius: var(--radius-control);
  background: var(--color-input-bg);
  color: var(--color-input-color);
  font: inherit;
  text-align: left;
  cursor: pointer;
}
.select__wrapper.active {
  border-color: var(--focus-ring);
}
.select__wrapper:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
.select__label {
  min-width: 0;
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.select__arrow {
  flex-shrink: 0;
  color: var(--color-sub-text);
  transition: transform 150ms ease-out;
}
.select__arrow.is-reverse {
  transform: rotate(180deg);
}
.select__dropdown {
  position: fixed;
  width: max-content;
  min-width: 12rem;
  max-width: calc(100vw - 1.5rem);
  box-sizing: border-box;
  padding: 0.4rem;
  overflow-y: auto;
  overscroll-behavior: contain;
  border: 1px solid var(--color-line);
  border-radius: var(--radius-control);
  background: var(--color-card-bg);
  color: var(--color-main-text);
  box-shadow: var(--shadow-pop);
}
</style>
