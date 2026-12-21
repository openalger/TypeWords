<script setup lang="ts">
import { nextTick, onMounted, onUnmounted, useId, watch } from 'vue'
import Tooltip from '../Tooltip.vue'
import BaseButton from '../BaseButton.vue'
import { useI18n } from 'vue-i18n'
import { modalStack } from './stack.ts'

export interface ModalProps {
  modelValue?: boolean
  showClose?: boolean
  title?: string
  content?: string
  fullScreen?: boolean
  padding?: boolean
  footer?: boolean
  header?: boolean
  confirmButtonText?: string
  cancelButtonText?: string
  keyboard?: boolean
  closeOnClickBg?: boolean
  onConfirm?: any
  beforeClose?: any
  t?: any
}

const props = withDefaults(defineProps<ModalProps>(), {
  modelValue: undefined,
  showClose: true,
  closeOnClickBg: true,
  fullScreen: false,
  footer: false,
  header: true,
  confirmButtonText: '',
  cancelButtonText: '',
  keyboard: true,
})

//在Message.confirm里面，因为是一个新的vue实例，所有没有i18n，只能靠外面传
const localeT = $computed(() => {
  if (props.t) return props.t
  const { t: i18nT } = useI18n()
  return i18nT
})

const emit = defineEmits(['update:modelValue', 'close', 'ok', 'cancel'])

let confirmButtonLoading = $ref(false)
let zIndex = $ref(999)
let visible = $ref(false)
let closing = false
let closeTimer: ReturnType<typeof setTimeout> | undefined
let previousFocus: HTMLElement | null = null
const titleId = useId()
let maskRef = $ref<HTMLDivElement>(null)
let modalRef = $ref<HTMLDivElement>(null)
let id = Date.now()

function releaseBackground() {
  if (modalStack.length) return
  const root = document.getElementById('__nuxt')
  if (root?.hasAttribute('data-modal-inert')) {
    root.inert = root.dataset.modalInert === 'true'
    delete root.dataset.modalInert
  }
}

function unregister() {
  const index = modalStack.findIndex(item => item.id === id)
  if (index > -1) modalStack.splice(index, 1)
}

async function close() {
  if (!visible || closing) return
  closing = true
  if (props.beforeClose && !(await props.beforeClose())) {
    closing = false
    return
  }
  maskRef?.classList.add('is-closing')
  modalRef?.classList.add('is-closing')
  await new Promise(resolve => {
    closeTimer = setTimeout(resolve, 150)
  })
  unregister()
  visible = false
  closing = false
  emit('update:modelValue', false)
  emit('close')
}

watch(
  () => props.modelValue,
  n => {
    if (n) {
      id = Date.now()
      modalStack.push({ id, close })
      zIndex = 2000 + modalStack.length * 10
      visible = true
    } else {
      close()
    }
  }
)

onMounted(() => {
  if (props.modelValue === undefined || props.modelValue) {
    visible = true
    id = Date.now()
    modalStack.push({ id, close })
    zIndex = 2000 + modalStack.length * 10
  }
})

onUnmounted(() => {
  clearTimeout(closeTimer)
  window.removeEventListener('keydown', onKeyDown)
  unregister()
  releaseBackground()
  if (previousFocus?.isConnected) previousFocus.focus({ preventScroll: true })
})

watch(
  () => visible,
  async n => {
    if (n) {
      previousFocus = document.activeElement as HTMLElement
      const root = document.getElementById('__nuxt')
      if (root && !root.hasAttribute('data-modal-inert')) {
        root.dataset.modalInert = String(root.inert)
        root.inert = true
      }
      window.addEventListener('keydown', onKeyDown)
      await nextTick()
      modalRef?.focus({ preventScroll: true })
    } else {
      window.removeEventListener('keydown', onKeyDown)
      releaseBackground()
      if (previousFocus?.isConnected) previousFocus.focus({ preventScroll: true })
    }
  }
)

async function onKeyDown(e: KeyboardEvent) {
  if (modalStack[modalStack.length - 1]?.id !== id) return
  if (e.key === 'Escape' && props.keyboard) {
    e.preventDefault()
    await cancel()
  }
  if (e.key !== 'Tab') return
  const elements = Array.from(
    document.querySelectorAll<HTMLElement>(
      'button:not(:disabled), a[href], input:not(:disabled), select:not(:disabled), textarea:not(:disabled), [tabindex]:not([tabindex="-1"])'
    )
  ).filter(el => {
    if (el.closest('[inert]') || !el.getClientRects().length || getComputedStyle(el).visibility === 'hidden')
      return false
    const dialog = el.closest('.modal-root')
    return !dialog || dialog.getAttribute('data-modal-id') === String(id)
  })
  const first = elements[0]
  const last = elements[elements.length - 1]
  if (!first) {
    e.preventDefault()
    modalRef?.focus({ preventScroll: true })
  } else if (e.shiftKey && (document.activeElement === first || document.activeElement === modalRef)) {
    e.preventDefault()
    last.focus({ preventScroll: true })
  } else if (!e.shiftKey && document.activeElement === last) {
    e.preventDefault()
    first.focus({ preventScroll: true })
  }
}

async function ok() {
  if (props.onConfirm) {
    confirmButtonLoading = true
    try {
      const res = await props.onConfirm()
      if (res === false) return
    } finally {
      confirmButtonLoading = false
    }
  }
  emit('ok')
  await close()
}

async function cancel() {
  emit('cancel')
  await close()
}
</script>

<template>
  <Teleport to="body">
    <div class="modal-root" :style="{ 'z-index': zIndex }" :data-modal-id="id" v-if="visible">
      <div class="modal-mask" ref="maskRef" v-if="!fullScreen" @click.stop="closeOnClickBg && close()"></div>
      <div
        class="modal"
        ref="modalRef"
        role="dialog"
        aria-modal="true"
        tabindex="-1"
        :aria-labelledby="header && title ? titleId : undefined"
        :aria-label="!header || !title ? title || localeT('confirm') : undefined"
        :class="[fullScreen ? 'full' : 'window', content && 'w-84', { 'has-close': showClose }]"
      >
        <Tooltip :title="localeT('close')" v-if="showClose">
          <button type="button" @click="close" class="close" :aria-label="localeT('close')">
            <IconFluentDismiss20Regular width="24" aria-hidden="true" />
          </button>
        </Tooltip>
        <div class="modal-header" v-if="header">
          <div :id="titleId" class="title">{{ props.title }}</div>
        </div>
        <div class="modal-body" :class="{ padding }">
          <slot></slot>
          <div v-if="content" class="pt-4 max-h-60vh">{{ content }}</div>
        </div>
        <div class="modal-footer" v-if="footer">
          <slot name="footer">
            <div class="left flex items-end">
              <slot name="footer-left"></slot>
            </div>
            <div class="right">
              <BaseButton type="info" @click="cancel">{{ cancelButtonText || localeT('cancel') }}</BaseButton>
              <BaseButton id="dialog-ok" :loading="confirmButtonLoading" @click="ok"
                >{{ confirmButtonText || localeT('confirm') }}
              </BaseButton>
            </div>
          </slot>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<style scoped lang="scss">
.modal-root {
  position: fixed;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: max(0.75rem, env(safe-area-inset-top, 0px)) max(0.75rem, env(safe-area-inset-right, 0px))
    max(0.75rem, env(safe-area-inset-bottom, 0px)) max(0.75rem, env(safe-area-inset-left, 0px));
  box-sizing: border-box;

  .modal-mask {
    position: fixed;
    inset: 0;
    background: var(--overlay-backdrop);
    transition: opacity 150ms ease-out;
  }
  .is-closing {
    opacity: 0;
  }

  .modal {
    position: relative;
    display: flex;
    flex-direction: column;
    min-width: 0;
    max-width: 100%;
    max-height: calc(100dvh - 1.5rem - env(safe-area-inset-top, 0px) - env(safe-area-inset-bottom, 0px));
    box-sizing: border-box;
    overflow: hidden;
    border: 1px solid var(--color-line);
    border-radius: 1rem;
    background: var(--color-card-bg);
    color: var(--color-main-text);
    box-shadow: var(--shadow-pop);
    transition: opacity 150ms ease-out;
  }

  .full {
    width: 100%;
    height: 100%;
    max-height: 100%;
    border-radius: 0;
  }
  .close {
    position: absolute;
    right: 0.6rem;
    top: 0.6rem;
    z-index: 2;
    display: grid;
    place-items: center;
    width: 2.75rem;
    height: 2.75rem;
    padding: 0;
    border: none;
    border-radius: var(--radius-control);
    background: transparent;
    color: var(--color-sub-text);
    cursor: pointer;
  }
  .close:hover {
    background: var(--color-third);
    color: var(--color-main-text);
  }
  .modal-header {
    flex-shrink: 0;
    padding: 1.2rem 3.75rem 0.6rem 1.25rem;
  }
  .modal-header .title {
    font-size: 1.15rem;
    font-weight: 700;
    line-height: 1.4;
    overflow-wrap: anywhere;
  }
  .modal-body {
    display: flex;
    flex: 1;
    min-height: 0;
    min-width: 0;
    max-width: 100%;
    box-sizing: border-box;
    overflow: auto;
    overscroll-behavior: contain;
    line-height: 1.5;
  }
  .modal-body.padding {
    padding: 0.75rem 1.25rem;
  }
  .modal-body > :deep(*) {
    min-width: 0;
    max-width: 100%;
    box-sizing: border-box;
  }
  .modal.has-close:not(:has(.modal-header)) .modal-body {
    padding-top: 3.5rem;
  }
  .modal-footer {
    display: flex;
    flex-shrink: 0;
    flex-wrap: wrap;
    gap: 0.75rem;
    padding: 1rem 1.25rem;
    border-top: 1px solid var(--color-line);
  }
  .modal-footer .left {
    min-width: 0;
  }
  .modal-footer .right {
    display: flex;
    flex: 1;
    justify-content: flex-end;
    flex-wrap: wrap;
    min-width: 0;
    gap: 0.5rem;
  }
}

@media (max-width: 40rem) {
  .modal-root {
    .modal-header {
      padding-left: 1rem;
    }
    .modal-body.padding {
      padding-inline: 1rem;
    }
    .modal-footer {
      padding: 0.9rem 1rem;
    }
  }
}
</style>
