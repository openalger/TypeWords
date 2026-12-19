<template>
  <Transition :name="anim ? 'message-fade' : ''" appear>
    <div
      v-if="visible"
      class="message"
      :class="{ [type]: true, shadow }"
      @mouseenter="handleMouseEnter"
      @mouseleave="handleMouseLeave"
    >
      <div class="message-content">
        <IconFluentCheckmarkCircle20Filled v-if="props.type === 'success'" class="message-icon" />
        <IconFluentWarning20Filled v-else-if="props.type === 'warning'" class="message-icon" />
        <IconFluentInfo20Filled v-else-if="props.type === 'info'" class="message-icon" />
        <IconFluentDismissCircle20Filled v-else class="message-icon" />
        <span class="message-text">{{ message }}</span>

        <button v-if="action" class="message-action" @click="handleAction">{{ action.text }}</button>

        <Close v-if="showClose" class="message-close" @click="close" />
      </div>
    </div>
  </Transition>
</template>

<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from 'vue'
import { Close } from '../icon'

interface ToastAction {
  text: string
  onClick?: () => void
}

interface Props {
  message: string
  type?: 'success' | 'warning' | 'info' | 'error'
  duration?: number
  showClose?: boolean
  shadow?: boolean
  anim?: boolean
  action?: ToastAction
}

const props = withDefaults(defineProps<Props>(), {
  type: 'info',
  duration: 3000,
  showClose: false,
  shadow: true,
  anim: true,
})

const emit = defineEmits(['close'])
const visible = ref(false)
let timer = null

const startTimer = () => {
  if (props.duration > 0) {
    timer = setTimeout(close, props.duration)
  }
}

const clearTimer = () => {
  if (timer) {
    clearTimeout(timer)
    timer = null
  }
}

const handleMouseEnter = () => {
  clearTimer()
}

const handleMouseLeave = () => {
  startTimer()
}

const handleAction = () => {
  props.action?.onClick?.()
}

const close = () => {
  visible.value = false
  // 延迟发出close事件，等待动画完成
  setTimeout(() => {
    emit('close')
  }, 300) // 等待动画完成（0.3秒）
}

onMounted(() => {
  visible.value = true
  startTimer()
})

onBeforeUnmount(() => {
  clearTimer()
})

// 暴露方法给父组件
defineExpose({
  close,
  show: () => {
    visible.value = true
    startTimer()
  },
})
</script>

<style scoped lang="scss">
.message {
  pointer-events: auto;
  width: fit-content;
  max-width: min(460px, calc(100vw - 24px));
  padding: 0.65rem 0.8rem;
  border: 2px solid var(--color-line);
  border-bottom-width: 4px;
  border-radius: 1rem;
  background: var(--color-card-bg);
  color: var(--color-main-text);
  font-family: var(--font-display);
  font-size: 0.88rem;
  font-weight: 600;
  line-height: 1.5;
  transition: all 0.25s ease;

  &.shadow {
    box-shadow: var(--shadow-pop);
  }

  &.success {
    background: var(--color-accent-soft);
    border-color: var(--color-accent);
    border-bottom-color: var(--color-accent-2);
    color: var(--color-accent-strong);
  }

  &.warning {
    background: var(--color-yellow-soft);
    border-color: var(--color-yellow);
    border-bottom-color: var(--color-orange);
    color: var(--color-orange-strong);
  }

  &.info {
    background: var(--color-card-bg);
    border-color: var(--color-line);
    color: var(--color-main-text);
  }

  &.error {
    background: var(--color-red-soft);
    border-color: var(--color-red);
    border-bottom-color: var(--color-red-strong);
    color: var(--color-red-strong);
  }
}

.message-content {
  display: flex;
  align-items: flex-start;
  gap: 0.55rem;
  min-width: 0;
}

.message-icon {
  width: 1.25rem;
  height: 1.25rem;
  flex-shrink: 0;
  margin-top: 0.08rem;
}

.message-text {
  flex: 1;
  min-width: 0;
  line-height: 1.5;
  white-space: normal;
  overflow-wrap: anywhere;
}

.message-action {
  flex-shrink: 0;
  align-self: center;
  margin-left: 0.25rem;
  padding: 0.3rem 0.65rem;
  border: 2px solid transparent;
  border-bottom-width: 3px;
  border-bottom-color: var(--color-accent-2);
  border-radius: 0.65rem;
  background: var(--color-accent);
  color: #163500;
  font-family: var(--font-display);
  font-size: 0.78rem;
  font-weight: 800;
  line-height: 1.2;
  cursor: pointer;
  transition:
    transform 0.15s ease,
    background 0.15s ease;

  &:hover {
    background: var(--color-accent-2);
  }

  &:active {
    transform: translateY(2px);
    border-bottom-width: 1px;
  }
}

.message-close {
  width: 1.1rem;
  height: 1.1rem;
  flex-shrink: 0;
  align-self: center;
  cursor: pointer;
  opacity: 0.65;

  &:hover {
    opacity: 1;
  }
}

.message-fade-enter-active,
.message-fade-leave-active {
  transition: all 0.25s ease;
}

.message-fade-enter-from {
  opacity: 0;
  transform: translateY(-10px) scale(0.97);
}

.message-fade-leave-to {
  opacity: 0;
  transform: translateY(-10px) scale(0.97);
}

@media (max-width: 768px) {
  .message {
    max-width: calc(100vw - 24px);
    padding: 0.6rem 0.7rem;
    border-radius: 0.9rem;
    font-size: 0.84rem;
  }
}
</style>
