<script setup lang="ts">
import { getAppFloatingPadding } from './floating'
import { autoUpdate, computePosition, flip, offset, shift, size } from '@floating-ui/dom'
import { nextTick, onBeforeUnmount, ref, watch } from 'vue'

const props = defineProps<{ disabled?: boolean }>()
const open = ref(false)
const trigger = ref<HTMLButtonElement>()
const menu = ref<HTMLDivElement>()
const position = ref({ left: '0px', top: '0px', zIndex: 'var(--z-dropdown)' })
let cleanup: (() => void) | undefined

async function updatePosition() {
  if (!trigger.value || !menu.value) return
  const modal = trigger.value.closest('.modal-root')
  const padding = getAppFloatingPadding(trigger.value)
  const result = await computePosition(trigger.value, menu.value, {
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

function close() {
  open.value = false
  trigger.value?.focus({ preventScroll: true })
}

watch(open, async value => {
  cleanup?.()
  cleanup = undefined
  if (!value) return
  await nextTick()
  if (!open.value || !trigger.value || !menu.value) return
  cleanup = autoUpdate(trigger.value, menu.value, updatePosition)
  menu.value.querySelector<HTMLButtonElement>('button:not(:disabled)')?.focus({ preventScroll: true })
})
watch(
  () => props.disabled,
  value => {
    if (value) open.value = false
  }
)
onBeforeUnmount(() => cleanup?.())
</script>

<template>
  <div class="option-button" :class="{ 'is-disabled': disabled }">
    <div class="option-wrap" @click="open = false"><slot></slot></div>
    <button
      ref="trigger"
      type="button"
      class="more"
      :disabled="disabled"
      :aria-label="$t('more')"
      :aria-expanded="open"
      @click.stop="open = !open"
      @keydown.down.prevent="open = true"
      @keydown.esc.prevent="close"
    >
      <IconFluentChevronDown20Regular class="chevron" :class="{ 'rotate-180': open }" aria-hidden="true" />
    </button>
    <Teleport to="body">
      <div
        v-if="open"
        class="option-backdrop"
        :style="{ zIndex: Number(position.zIndex) ? Number(position.zIndex) - 1 : 'calc(var(--z-dropdown) - 1)' }"
        @click="close"
      ></div>
      <div
        v-if="open"
        ref="menu"
        class="options"
        :style="position"
        @click="open = false"
        @keydown.esc.stop.prevent="close"
      >
        <div class="options-inner"><slot name="options"></slot></div>
      </div>
    </Teleport>
  </div>
</template>

<style scoped lang="scss">
.option-button {
  display: flex;
  min-width: 0;
  box-sizing: border-box;
}

.option-wrap {
  display: flex;
  flex: 1;
  min-width: 0;

  :deep(.base-button) {
    width: 100%;
    border-top-right-radius: 0 !important;
    border-bottom-right-radius: 0 !important;
  }
}

.more {
  display: grid;
  place-items: center;
  flex-shrink: 0;
  width: 2.75rem;
  box-sizing: border-box;
  padding: 0;
  border: 2px solid transparent;
  border-bottom-width: 3px;
  border-radius: 0 var(--radius-control) var(--radius-control) 0;
  background: var(--btn-primary);
  color: var(--color-accent-ink);
  border-left-color: var(--btn-primary-shadow);
  border-bottom-color: var(--btn-primary-shadow);
  cursor: pointer;

  .chevron {
    width: 1.1rem;
    height: 1.1rem;
    transition: transform 150ms ease-out;
  }
  &:disabled {
    cursor: not-allowed;
  }
}

.option-button.is-disabled .more {
  background: var(--btn-primary-disabled);
  color: var(--color-sub-text);
  border-color: var(--color-line);
  pointer-events: none;
}

.orange-btn .more {
  background: var(--btn-orange);
  color: var(--color-warning-ink);
  border-left-color: var(--btn-orange-shadow);
  border-bottom-color: var(--btn-orange-shadow);
}

.option-backdrop {
  position: fixed;
  inset: 0;
}

.options {
  position: fixed;
  min-width: 12rem;
  max-width: calc(100vw - 1.5rem);
  box-sizing: border-box;
  overflow-y: auto;
  overscroll-behavior: contain;
  border: 1px solid var(--color-line);
  border-radius: var(--radius-control);
  background: var(--color-card-bg);
  box-shadow: var(--shadow-pop);

  .options-inner {
    display: flex;
    flex-direction: column;
    gap: 0.4rem;
    padding: 0.45rem;
  }
  :deep(.base-button) {
    width: 100%;
    margin-left: 0 !important;
  }
}
</style>
