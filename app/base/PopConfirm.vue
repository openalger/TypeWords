<script lang="ts">
import { getAppFloatingPadding } from './floating'
import { autoUpdate, computePosition, flip, offset, shift, size } from '@floating-ui/dom'
import { cloneVNode, computed, defineComponent, h, nextTick, onBeforeUnmount, ref, Teleport, useId, watch } from 'vue'
import type { PropType } from 'vue'
import { useI18n } from 'vue-i18n'
import BaseButton from './BaseButton.vue'

type TitleItem = { text: string; type: 'normal' | 'bold' | 'red' | 'redBold' }

export default defineComponent({
  name: 'PopConfirm',
  props: {
    title: { type: [String, Array] as PropType<string | TitleItem[]>, default: '' },
    disabled: { type: Boolean, default: false },
  },
  emits: ['confirm'],
  setup(props, { slots, emit }) {
    const { t } = useI18n()
    const show = ref(false)
    const popup = ref<HTMLElement>()
    const position = ref({ left: '0px', top: '0px', zIndex: 'var(--z-dropdown)' })
    const id = useId()
    const items = computed(() =>
      typeof props.title === 'string' ? [{ text: props.title, type: 'normal' }] : props.title
    )
    let trigger: HTMLElement | undefined
    let cleanup: (() => void) | undefined

    function hide(restoreFocus = true) {
      show.value = false
      if (restoreFocus) trigger?.focus({ preventScroll: true })
    }
    function onOutside(event: PointerEvent) {
      if (!trigger?.contains(event.target as Node) && !popup.value?.contains(event.target as Node)) hide(false)
    }
    function onKeydown(event: KeyboardEvent) {
      if (event.key === 'Escape' && show.value) {
        event.stopPropagation()
        hide()
      }
    }
    function open(event: MouseEvent) {
      if (props.disabled) {
        emit('confirm')
        return
      }
      event.stopPropagation()
      trigger = event.currentTarget as HTMLElement
      show.value = !show.value
    }
    async function updatePosition() {
      if (!trigger || !popup.value) return
      const modal = trigger.closest('.modal-root')
      const padding = getAppFloatingPadding(trigger)
      const result = await computePosition(trigger, popup.value, {
        strategy: 'fixed',
        placement: 'top',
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
    watch(show, async value => {
      cleanup?.()
      cleanup = undefined
      document.removeEventListener('pointerdown', onOutside)
      document.removeEventListener('keydown', onKeydown)
      if (!value) return
      await nextTick()
      if (!show.value || !trigger || !popup.value) return
      cleanup = autoUpdate(trigger, popup.value, updatePosition)
      document.addEventListener('pointerdown', onOutside)
      document.addEventListener('keydown', onKeydown)
      popup.value.querySelector<HTMLButtonElement>('button')?.focus()
    })
    onBeforeUnmount(() => {
      cleanup?.()
      document.removeEventListener('pointerdown', onOutside)
      document.removeEventListener('keydown', onKeydown)
    })

    return () => {
      const node = slots.default?.()[0]
      if (!node) return null
      const child = cloneVNode(node)
      child.props = { ...child.props, onClick: open }
      return h('div', { class: 'pop-confirm' }, [
        child,
        h(
          Teleport,
          { to: 'body' },
          show.value
            ? h(
                'div',
                {
                  ref: popup,
                  class: 'pop-confirm-content',
                  role: 'dialog',
                  'aria-labelledby': id,
                  style: position.value,
                  onKeydown,
                },
                [
                  h(
                    'div',
                    { id, class: 'title-content' },
                    items.value.map((item, index) =>
                      h('div', { key: index, class: ['title-item', item.type] }, item.text)
                    )
                  ),
                  h('div', { class: 'options' }, [
                    h(BaseButton, { type: 'info', onClick: () => hide() }, { default: () => t('cancel') }),
                    h(
                      BaseButton,
                      {
                        onClick: () => {
                          hide(false)
                          emit('confirm')
                        },
                      },
                      { default: () => t('confirm') }
                    ),
                  ]),
                ]
              )
            : []
        ),
      ])
    }
  },
})
</script>

<style scoped lang="scss">
.pop-confirm {
  display: inline-flex;
  min-width: 0;
  max-width: 100%;
}
.pop-confirm-content {
  position: fixed;
  width: 19rem;
  max-width: calc(100vw - 1.5rem);
  max-height: calc(100dvh - 1.5rem);
  box-sizing: border-box;
  padding: 1rem;
  overflow-y: auto;
  overscroll-behavior: contain;
  border: 1px solid var(--color-line);
  border-radius: var(--radius-control);
  background: var(--color-tooltip-bg);
  color: var(--color-main-text);
  box-shadow: var(--shadow-pop);
  font-size: 0.9rem;
  line-height: 1.5;
  overflow-wrap: anywhere;

  .title-item + .title-item {
    margin-top: 0.3rem;
  }
  .bold,
  .redBold {
    font-weight: 700;
  }
  .red,
  .redBold {
    color: var(--color-red-strong);
  }
  .options {
    display: flex;
    justify-content: flex-end;
    flex-wrap: wrap;
    gap: 0.5rem;
    margin-top: 1rem;
  }
}
</style>
