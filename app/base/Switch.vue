<script setup lang="ts">
import { ref, computed, watch } from 'vue'

interface IProps {
  modelValue: boolean
  disabled?: boolean
  width?: number // 开关宽度，默认 40px
  activeText?: string // 开启状态显示文字
  inactiveText?: string // 关闭状态显示文字
  type?: 'primary' | 'info'
}

const props = withDefaults(defineProps<IProps>(), {
  activeText: '开',
  inactiveText: '关',
  type: 'primary',
})

const emit = defineEmits(['update:modelValue', 'change'])

const isChecked = ref(props.modelValue)

watch(
  () => props.modelValue,
  val => {
    isChecked.value = val
  }
)

const toggle = () => {
  if (props.disabled) return
  isChecked.value = !isChecked.value
  emit('update:modelValue', isChecked.value)
  emit('change', isChecked.value)
}

const switchWidth = computed(() => props.width ?? 44)
const switchHeight = computed(() => (switchWidth.value / 2) | 0)
const ballSize = computed(() => switchHeight.value - 4)
</script>

<template>
  <button
    type="button"
    class="switch-target"
    :disabled="disabled"
    role="switch"
    :aria-checked="isChecked"
    :aria-label="$attrs['aria-label'] || (isChecked ? activeText : inactiveText)"
    :style="{ width: Math.max(44, switchWidth) + 'px' }"
    @click="toggle"
  >
    <span
      class="switch"
      :class="{ checked: isChecked, disabled, [type]: true }"
      :style="{ width: switchWidth + 'px', height: switchHeight + 'px', borderRadius: switchHeight + 'px' }"
    >
      <transition name="fade">
        <span class="text left" v-if="isChecked && activeText">{{ activeText }}</span>
      </transition>
      <div
        class="ball"
        :style="{
          width: ballSize + 'px',
          height: ballSize + 'px',
          transform: isChecked ? 'translateX(' + (switchWidth - ballSize - 2) + 'px)' : 'translateX(2px)',
        }"
      ></div>
      <transition name="fade">
        <span class="text right" v-if="!isChecked && inactiveText">{{ inactiveText }}</span>
      </transition>
    </span>
  </button>
</template>

<style scoped lang="scss">
.switch-target {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  min-height: 44px;
  padding: 0;
  border: none;
  border-radius: var(--radius-control);
  background: transparent;
  cursor: pointer;
}
.switch-target:disabled {
  cursor: not-allowed;
}

.switch {
  @apply inline-flex items-center user-select-none position-relative;
  transition: background-color 150ms ease-out;

  .ball {
    @apply bg-white rounded-full transition-transform duration-300 box-shadow-sm absolute;
  }

  .text {
    @apply absolute text-xs   user-select-none;
    font-size: 0.75rem;
    &.left {
      @apply ml-1.5;
    }
    &.right {
      @apply right-1.5;
    }
  }

  &.primary {
    background: var(--color-fourth);

    .ball {
      background: #fff;
      box-shadow: 0 1px 4px rgba(15, 23, 42, 0.2);
    }
    .text {
      color: var(--color-main-text);
    }
    &.checked {
      background: var(--color-accent);
      .text {
        color: var(--color-accent-ink);
      }
    }
  }

  &.info {
    background: var(--color-third);

    .ball {
      background: #fff;
    }
    .text {
      color: var(--color-sub-text);
    }
    &.checked {
      background: var(--color-accent);
      .text {
        color: var(--color-accent-ink);
      }
    }
  }

  &.disabled {
    @apply cursor-not-allowed opacity-60;
  }
}
</style>
