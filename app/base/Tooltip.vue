<script lang="ts">
import { getAppFloatingPadding } from './floating'
import { suspendPracticeKeyboard } from '@/core/hooks/event'
import { autoUpdate, computePosition, flip, offset, shift, size } from '@floating-ui/dom'
import { cloneVNode, Comment, defineComponent, h, nextTick, onBeforeUnmount, ref, Teleport, useId, watch } from 'vue'

export default defineComponent({
  name: 'Tooltip',
  inheritAttrs: false,
  props: {
    title: { type: String, default: '' },
    disabled: { type: Boolean, default: false },
    help: { type: Boolean, default: false },
  },
  setup(props, { slots, attrs }) {
    const show = ref(false)
    const tip = ref<HTMLElement>()
    const position = ref({ left: '0px', top: '0px' })
    const id = useId()
    let hoverTimer: ReturnType<typeof setTimeout> | undefined
    let hideTimer: ReturnType<typeof setTimeout> | undefined
    let cleanup: (() => void) | undefined
    let activeTrigger: HTMLElement | undefined
    let pinned = false
    let releaseKeyboard: (() => void) | undefined

    function cancelHide() {
      clearTimeout(hideTimer)
    }
    function onOutside(event: PointerEvent) {
      const target = event.target as Node
      if (!tip.value?.contains(target) && !activeTrigger?.contains(target)) hide()
    }
    function hide() {
      clearTimeout(hoverTimer)
      clearTimeout(hideTimer)
      cleanup?.()
      cleanup = undefined
      document.removeEventListener('pointerdown', onOutside)
      releaseKeyboard?.()
      releaseKeyboard = undefined
      pinned = false
      show.value = false
    }
    function scheduleHide() {
      clearTimeout(hoverTimer)
      if (!pinned) hideTimer = setTimeout(hide, 120)
    }
    async function reveal(trigger: HTMLElement) {
      if (props.disabled || (!props.title && !slots.reference)) return
      cancelHide()
      activeTrigger = trigger
      if (props.help && !releaseKeyboard) releaseKeyboard = suspendPracticeKeyboard()
      show.value = true
      await nextTick()
      if (!show.value || !tip.value) return
      cleanup?.()
      document.addEventListener('pointerdown', onOutside)
      cleanup = autoUpdate(trigger, tip.value, async () => {
        if (!tip.value) return
        const padding = getAppFloatingPadding(trigger)
        const result = await computePosition(trigger, tip.value, {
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
        position.value = { left: `${result.x}px`, top: `${result.y}px` }
      })
    }
    function onHover(event: PointerEvent) {
      if (props.help || event.pointerType !== 'mouse') return
      const trigger = event.currentTarget as HTMLElement
      cancelHide()
      clearTimeout(hoverTimer)
      hoverTimer = setTimeout(() => reveal(trigger), 800)
    }
    function onFocus(event: FocusEvent) {
      const trigger = event.currentTarget as HTMLElement
      if (props.help || !trigger.matches(':focus-visible')) return
      clearTimeout(hoverTimer)
      reveal(trigger)
    }
    function onBlur(event: FocusEvent) {
      if (pinned && event.relatedTarget && !tip.value?.contains(event.relatedTarget as Node)) hide()
      else scheduleHide()
    }
    function onKeydown(event: KeyboardEvent) {
      if (event.key === 'Escape' && show.value) {
        if (props.help) event.stopPropagation()
        hide()
        if (props.help) activeTrigger?.focus({ preventScroll: true })
      }
    }
    function onHelpClick(event: MouseEvent) {
      event.stopPropagation()
      if (show.value && pinned) hide()
      else {
        pinned = true
        reveal(event.currentTarget as HTMLElement)
      }
    }
    watch(
      () => props.disabled,
      value => {
        if (value) hide()
      }
    )
    watch(
      () => props.help,
      value => {
        if (value && show.value && !releaseKeyboard) releaseKeyboard = suspendPracticeKeyboard()
        if (!value) {
          releaseKeyboard?.()
          releaseKeyboard = undefined
        }
      }
    )
    onBeforeUnmount(hide)

    return () => {
      const trigger = slots.default?.().find(node => node.type !== Comment)
      if (!trigger) return null
      const events = {
        onPointerenter: onHover,
        onPointerleave: scheduleHide,
        onFocusin: onFocus,
        onFocusout: onBlur,
        onKeydown,
        'aria-describedby': show.value
          ? `${trigger.props?.['aria-describedby'] || ''} ${id}`.trim()
          : trigger.props?.['aria-describedby'],
      }
      const node = props.help
        ? h(
            'button',
            {
              ...attrs,
              ...events,
              type: 'button',
              class: ['tip-trigger', attrs.class],
              disabled: props.disabled,
              'aria-label': attrs['aria-label'] || props.title || '帮助',
              'aria-expanded': show.value,
              onClick: onHelpClick,
            },
            [trigger]
          )
        : cloneVNode(trigger, { ...attrs, ...events })
      return [
        node,
        h(
          Teleport,
          { to: 'body' },
          show.value
            ? h(
                'div',
                {
                  id,
                  ref: tip,
                  class: ['tip', { 'has-help': props.help }],
                  role: props.help ? 'dialog' : 'tooltip',
                  'aria-label': props.help ? attrs['aria-label'] || props.title || '帮助' : undefined,
                  style: position.value,
                  onPointerenter: cancelHide,
                  onPointerleave: scheduleHide,
                  onFocusin: cancelHide,
                  onFocusout: scheduleHide,
                  onKeydown,
                },
                [
                  props.help
                    ? h(
                        'div',
                        { class: 'tip-header' },
                        h(
                          'button',
                          {
                            type: 'button',
                            class: 'tip-close',
                            'aria-label': '关闭',
                            onClick: (event: MouseEvent) => {
                              event.stopPropagation()
                              hide()
                              activeTrigger?.focus({ preventScroll: true })
                            },
                          },
                          h('span', { 'aria-hidden': 'true' }, '×')
                        )
                      )
                    : null,
                  slots.reference?.() || props.title,
                ]
              )
            : []
        ),
      ]
    }
  },
})
</script>

<style scoped lang="scss">
.tip-trigger {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 2rem;
  min-height: 2rem;
  max-width: 100%;
  flex-shrink: 0;
  box-sizing: border-box;
  padding: 0.15rem;
  border: none;
  border-radius: var(--radius-control);
  background: transparent;
  color: inherit;
  font: inherit;
  cursor: help;
}
.tip-trigger:focus-visible {
  outline: 2px solid var(--focus-ring);
  outline-offset: 3px;
}
.tip-trigger:active {
  background: var(--color-accent-soft);
}
@media (hover: hover) {
  .tip-trigger:hover {
    background: var(--color-third);
  }
}
@media (pointer: coarse) {
  .tip-trigger {
    min-width: 44px;
    min-height: 44px;
  }
}

.tip {
  position: fixed;
  z-index: var(--z-tooltip);
  width: max-content;
  max-width: min(22rem, calc(100vw - 1.5rem));
  max-height: calc(100dvh - 1.5rem);
  box-sizing: border-box;
  padding: 0.65rem 0.8rem;
  overflow-y: auto;
  overscroll-behavior: contain;
  border: 1px solid var(--color-line);
  border-radius: var(--radius-control);
  background: var(--color-tooltip-bg);
  color: var(--color-main-text);
  box-shadow: var(--shadow-pop);
  font-size: 0.875rem;
  line-height: 1.5;
  overflow-wrap: anywhere;
}
.tip-header {
  position: sticky;
  top: 0;
  z-index: 1;
  display: flex;
  justify-content: flex-end;
  background: var(--color-tooltip-bg);
}
.tip-close {
  display: grid;
  place-items: center;
  width: 2rem;
  height: 2rem;
  padding: 0;
  border: none;
  border-radius: var(--radius-control);
  background: transparent;
  color: var(--color-sub-text);
  font-size: 1.5rem;
  cursor: pointer;
}
@media (pointer: coarse) {
  .tip-close {
    width: 44px;
    height: 44px;
  }
}
.has-help :deep(a) {
  scroll-margin-top: 44px;
}
</style>
