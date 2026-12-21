import { onDeactivated, onMounted, onUnmounted, watch, type WatchSource } from 'vue'
import { emitter, EventKey } from '../utils/eventBus'
import { useSettingStore } from '../stores'
import { isMobile } from '../utils'

const keyboardSuspensions = new Set<symbol>()
const nativeInputText = new WeakMap<InputEvent, string | null>()
let hiddenInputOwners = 0
const inputControls =
  'input, textarea, select, [contenteditable="true"], [role="slider"], [role="option"], [role="combobox"], [role="menu"], [role="dialog"], [aria-haspopup="listbox"], [aria-haspopup="menu"]'
const actionControls = 'button, a, [role="button"], [role="switch"]'

export function suspendPracticeKeyboard() {
  const token = Symbol()
  keyboardSuspensions.add(token)
  window.disableEventListener = true
  return () => {
    keyboardSuspensions.delete(token)
    window.disableEventListener = keyboardSuspensions.size > 0
  }
}

function resetPracticeInput(input: HTMLInputElement) {
  // 保留一个可删除字符，让软键盘在连续退格时始终有原生编辑事件。
  input.value = ' '
  input.setSelectionRange(1, 1)
}

export function focusPracticeKeyboard() {
  const input = document.getElementById('typing-listener') as HTMLInputElement
  resetPracticeInput(input)
  input.focus({ preventScroll: true })
}

function isPracticeControlEvent(event: KeyboardEvent) {
  const target = event.target
  if (!(target instanceof Element) || target.id === 'typing-listener') return false
  if (target.closest(inputControls)) return true
  return (event.key === 'Enter' || event.key === ' ') && Boolean(target.closest(actionControls))
}

const CODE_TO_CHAR: Record<string, string> = {
  ...Object.fromEntries('ABCDEFGHIJKLMNOPQRSTUVWXYZ'.split('').map(c => [`Key${c}`, c.toLowerCase()])),
  ...Object.fromEntries(Array.from({ length: 10 }, (_, i) => [`Digit${i}`, String(i)])),
  ...Object.fromEntries(Array.from({ length: 10 }, (_, i) => [`Numpad${i}`, String(i)])),
  Minus: '-',
  Equal: '=',
  BracketLeft: '[',
  BracketRight: ']',
  Semicolon: ';',
  Quote: "'",
  Comma: ',',
  Period: '.',
  Slash: '/',
  Backslash: '\\',
  Space: ' ',
  Backspace: 'Backspace',
}

const SHIFT_CODE_TO_CHAR: Record<string, string> = {
  Digit1: '!',
  Digit2: '@',
  Digit3: '#',
  Digit4: '$',
  Digit5: '%',
  Digit6: '^',
  Digit7: '&',
  Digit8: '*',
  Digit9: '(',
  Digit0: ')',
  Minus: '_',
  Equal: '+',
  BracketLeft: '{',
  BracketRight: '}',
  Semicolon: ':',
  Quote: '"',
  Comma: '<',
  Period: '>',
  Slash: '?',
  Backslash: '|',
}

const CHAR_TO_CODE: Record<string, string> = {}
for (const [code, char] of Object.entries(CODE_TO_CHAR)) {
  CHAR_TO_CODE[char] = code
  if (code.startsWith('Key')) {
    CHAR_TO_CODE[char.toUpperCase()] = code
  }
}
for (const [code, char] of Object.entries(SHIFT_CODE_TO_CHAR)) {
  CHAR_TO_CODE[char] = code
}

function charToCode(char: string) {
  return CHAR_TO_CODE[char] ?? ''
}

function getSelectedText() {
  return window.getSelection().toString().trim()
}

export function useWindowClick(cb: (e: PointerEvent) => void) {
  const add = () => {
    emitter.on(EventKey.closeOther, cb)
    window.addEventListener('click', cb)
  }
  onMounted(add)
  // onActivated(add)

  const remove = () => {
    window.removeEventListener('click', cb)
  }
  onUnmounted(remove)
  onDeactivated(remove)
}

export function useEventListener(type: string, listener: EventListenerOrEventListenerObject) {
  const invokeListener = (event: KeyboardEvent) => {
    if (typeof listener === 'function') {
      return (listener as EventListener)(event)
    }
    if (listener && typeof (listener as EventListenerObject).handleEvent === 'function') {
      return (listener as EventListenerObject).handleEvent(event)
    }
  }

  let cleanup: (() => void) | null = null

  const add = () => {
    const cleanupFns: Array<() => void> = []
    const registerCleanup = (fn: () => void) => cleanupFns.push(fn)

    const performCleanup = () => {
      while (cleanupFns.length) {
        const fn = cleanupFns.pop()
        try {
          fn()
        } catch (err) {
          console.warn('[useEventListener] cleanup error', err)
        }
      }
    }

    if (type === 'keydown') {
      const ensureMobileInput = () => {
        let input = document.querySelector('#typing-listener') as HTMLInputElement | null
        if (!input) {
          input = document.createElement('input')
          input.id = 'typing-listener'
          input.type = 'text'
          input.lang = 'en'
          input.inputMode = 'text'
          input.enterKeyHint = 'next'
          input.autocomplete = 'off'
          input.autocapitalize = 'none'
          input.setAttribute('autocorrect', 'off')
          input.setAttribute('writingsuggestions', 'false')
          input.spellcheck = false
          input.tabIndex = -1
          input.setAttribute('aria-label', '练习输入')
          resetPracticeInput(input)
          Object.assign(input.style, {
            position: 'fixed',
            top: '50vh',
            left: '50vw',
            opacity: '0',
            pointerEvents: 'none',
            width: '1px',
            height: '1px',
            zIndex: '-1',
            // left: '-9999px',
          })
        }
        if (!input.parentNode) {
          document.body.appendChild(input)
        }
        return input
      }

      const hiddenInput = ensureMobileInput()
      hiddenInputOwners++
      let isComposing = false

      const createSyntheticEvent = (payload: { key: string; code?: string; keyCode: number }) => {
        const base = {
          key: payload.key,
          code: payload.code ?? '',
          keyCode: payload.keyCode,
          which: payload.keyCode,
          ctrlKey: false,
          altKey: false,
          shiftKey: false,
          metaKey: false,
          repeat: false,
          isComposing: false,
          type,
          preventDefault() {},
          stopPropagation() {},
          stopImmediatePropagation() {},
        }
        return base as unknown as KeyboardEvent
      }

      const dispatchSyntheticKey = (payload: { key: string; code?: string; keyCode: number }) => {
        invokeListener(createSyntheticEvent(payload))
      }

      const dispatchInputKey = (key: string) => {
        const code = key === 'Backspace' ? 'Backspace' : charToCode(key)
        const keyCode =
          key === 'Backspace'
            ? 8
            : code === 'Space'
              ? 32
              : code.startsWith('Key')
                ? code.charCodeAt(3)
                : code.startsWith('Digit')
                  ? code.charCodeAt(5)
                  : 229
        dispatchSyntheticKey({ key, code, keyCode })
      }

      const handleCompositionStart = () => {
        isComposing = true
      }

      const handleCompositionEnd = (event: CompositionEvent) => {
        isComposing = false
        for (const char of event.data) dispatchInputKey(char)
        resetPracticeInput(hiddenInput)
      }

      const handleBeforeInput = (event: InputEvent) => {
        if (isComposing || event.isComposing || !event.cancelable) return
        if (event.inputType !== 'deleteContentBackward') return
        event.preventDefault()
        dispatchInputKey('Backspace')
        resetPracticeInput(hiddenInput)
      }

      const handleInput = (event: InputEvent) => {
        if (isComposing || event.isComposing) return
        let text = nativeInputText.get(event)
        if (text === undefined) {
          const value = hiddenInput.value
          text =
            event.inputType === 'deleteContentBackward' || !value
              ? null
              : value.startsWith(' ')
                ? value.slice(1)
                : value
          nativeInputText.set(event, text)
        }
        if (text === null) dispatchInputKey('Backspace')
        else for (const char of text) dispatchInputKey(char)
        resetPracticeInput(hiddenInput)
      }

      const handleFocusRequest = (event: MouseEvent | TouchEvent) => {
        const target = event.target as HTMLElement | null
        if (!target) return
        if (!window.location.pathname.includes('/practice')) return
        const typingWord = target.closest('#PracticeArea')
        if (!typingWord) return
        if (target.closest(`${inputControls}, ${actionControls}`)) return false
        if (!getSelectedText() && document.activeElement !== hiddenInput) focusPracticeKeyboard()
      }

      const windowListener = (e: KeyboardEvent) => {
        const plainKey = !e.ctrlKey && !e.metaKey && !e.altKey
        if (
          e.target === hiddenInput &&
          plainKey &&
          (e.isComposing ||
            (e.keyCode === 229 && e.key !== 'Enter') ||
            e.key === 'Process' ||
            e.key === 'Unidentified' ||
            e.key === 'Backspace' ||
            e.key === 'Delete' ||
            e.key.length === 1)
        ) {
          // 聚焦练习输入时只消费原生编辑事件，不按 key/code 或时间窗口去重。
          return
        }
        if (e.key === 'Process') return
        if (
          e.key === 'Enter' &&
          document.activeElement === hiddenInput &&
          window.matchMedia('(pointer: coarse)').matches &&
          plainKey &&
          !e.shiftKey
        ) {
          e.preventDefault()
          dispatchSyntheticKey({ key: ' ', code: 'Space', keyCode: 32 })
        } else {
          invokeListener(e)
        }
      }

      hiddenInput.addEventListener('compositionstart', handleCompositionStart)
      registerCleanup(() => hiddenInput.removeEventListener('compositionstart', handleCompositionStart))

      hiddenInput.addEventListener('compositionend', handleCompositionEnd)
      registerCleanup(() => hiddenInput.removeEventListener('compositionend', handleCompositionEnd))

      hiddenInput.addEventListener('beforeinput', handleBeforeInput, { capture: true })
      registerCleanup(() => hiddenInput.removeEventListener('beforeinput', handleBeforeInput, { capture: true }))

      hiddenInput.addEventListener('input', handleInput, { capture: true })
      registerCleanup(() => hiddenInput.removeEventListener('input', handleInput, { capture: true }))

      window.addEventListener('click', handleFocusRequest)
      registerCleanup(() => window.removeEventListener('click', handleFocusRequest))

      window.addEventListener('touchstart', handleFocusRequest)
      registerCleanup(() => window.removeEventListener('touchstart', handleFocusRequest))

      window.addEventListener(type, windowListener, { capture: true })
      registerCleanup(() => window.removeEventListener(type, windowListener, { capture: true }))

      registerCleanup(() => {
        hiddenInputOwners--
        if (!hiddenInputOwners) hiddenInput.remove()
      })
    } else {
      const windowListener = (event: Event) => invokeListener(event as KeyboardEvent)
      window.addEventListener(type, windowListener, { capture: true })
      registerCleanup(() => window.removeEventListener(type, windowListener, { capture: true }))
    }

    cleanup = () => {
      performCleanup()
      cleanup = null
    }
  }
  onMounted(add)

  const remove = () => {
    if (cleanup) cleanup()
  }

  onUnmounted(remove)
  onDeactivated(remove)
}

export function getShortcutKey(e: KeyboardEvent) {
  let shortcutKey = ''
  if (e.ctrlKey || e.metaKey) shortcutKey += 'Ctrl+'
  if (e.altKey) shortcutKey += 'Alt+'
  if (e.shiftKey) shortcutKey += 'Shift+'
  if (e.key !== 'Control' && e.key !== 'Alt' && e.key !== 'Shift') {
    if (e.keyCode >= 65 && e.keyCode <= 90) {
      shortcutKey += e.key.toUpperCase()
    } else {
      if (e.key === 'ArrowRight') {
        shortcutKey += '➡'
      } else if (e.key === 'ArrowLeft') {
        shortcutKey += '⬅'
      } else if (e.key === 'ArrowUp') {
        shortcutKey += '⬆'
      } else if (e.key === 'ArrowDown') {
        shortcutKey += '⬇'
      } else {
        //当空格为快捷键时，key为一个空字符，而代码里面写的快捷键是Space，导致匹配不上
        shortcutKey += e.key.trim() || e.code
      }
    }
  }
  shortcutKey = shortcutKey.trim()

  // console.log('key', shortcutKey)
  return shortcutKey
}

export function useStartKeyboardEventListener() {
  const settingStore = useSettingStore()

  useEventListener('keydown', (e: KeyboardEvent) => {
    if (window.disableEventListener || isPracticeControlEvent(e)) return
    // 保留浏览器的复制、全选和书签快捷键。
    if ((e.ctrlKey || e.metaKey) && ['KeyC', 'KeyA', 'KeyD'].includes(e.code)) return
    const shortcutKey = getShortcutKey(e)
    const shortcutEvents = []
    for (const [key, value] of Object.entries(settingStore.shortcutKeyMap)) {
      if (value === shortcutKey && emitter.all.get(key)?.length) shortcutEvents.push(key)
    }
    if (shortcutEvents.length) {
      e.preventDefault()
      for (const key of shortcutEvents) emitter.emit(key, e)
    } else if (
      ((e.keyCode >= 65 && e.keyCode <= 90) ||
        (e.keyCode >= 48 && e.keyCode <= 57) ||
        (e.keyCode >= 96 && e.keyCode <= 105) ||
        e.code === 'Slash' ||
        e.code === 'Quote' ||
        e.code === 'Comma' ||
        e.code === 'BracketLeft' ||
        e.code === 'BracketRight' ||
        e.code === 'Period' ||
        e.code === 'Minus' ||
        e.code === 'Equal' ||
        e.code === 'Semicolon' ||
        e.code === 'Backspace' ||
        e.code === 'Space' ||
        e.keyCode === 229) &&
      !e.ctrlKey &&
      !e.metaKey &&
      !e.altKey
    ) {
      if (isMobile() && e.keyCode === 229 && e.key === 'Unidentified') return
      e.preventDefault()
      if (e.target instanceof Element && e.target.closest(actionControls)) focusPracticeKeyboard()
      emitter.emit(EventKey.onTyping, e)
    } else {
      emitter.emit(EventKey.keydown, e)
    }
  })
  useEventListener('keyup', (e: KeyboardEvent) => {
    if (!window.disableEventListener) emitter.emit(EventKey.keyup, e)
  })
}

export function useOnKeyboardEventListener(onKeyDown: (e: KeyboardEvent) => void, onKeyUp: (e: KeyboardEvent) => void) {
  const add = () => {
    emitter.on(EventKey.keydown, onKeyDown)
    emitter.on(EventKey.keyup, onKeyUp)
  }
  onMounted(add)
  // onActivated(add)

  const remove = () => {
    emitter.off(EventKey.keydown, onKeyDown)
    emitter.off(EventKey.keyup, onKeyUp)
  }
  onUnmounted(remove)
  onDeactivated(remove)
}

//因为如果用useStartKeyboardEventListener局部变量控制，当出现多个hooks时就不行了，所以用全局变量来控制
export function useDisableEventListener(watchVal: WatchSource<unknown>) {
  if (typeof window === 'undefined') return
  let release: (() => void) | undefined
  watch(
    watchVal,
    value => {
      if (value) {
        if (!release) release = suspendPracticeKeyboard()
      } else {
        release?.()
        release = undefined
      }
    },
    { immediate: true }
  )
  onUnmounted(() => release?.())
}
