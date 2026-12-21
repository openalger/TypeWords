<script setup lang="ts">
import { onMounted, ref, watch } from 'vue'
import { useMediaQuery, useResizeObserver } from '@vueuse/core'
import { useSettingStore } from '@/core/stores/setting'

const settingStore = useSettingStore()
const isTouch = useMediaQuery('(pointer: coarse)', { ssrWidth: 1024 })
const footerRef = ref<HTMLElement>()
const footerHeight = ref(180)
useResizeObserver(footerRef, entries => {
  footerHeight.value = Math.ceil(entries[0].borderBoxSize?.[0]?.blockSize ?? entries[0].contentRect.height)
})
defineProps<{
  panelLeft: string
}>()

function collapseForMobile() {
  if (typeof window !== 'undefined' && window.matchMedia('(max-width: 1439px)').matches) {
    settingStore.showPanel = false
  }
}

onMounted(() => {
  collapseForMobile()
  watch(
    () => settingStore.load,
    loaded => {
      if (loaded) collapseForMobile()
    },
    { immediate: true }
  )
})
</script>

<template>
  <div class="practice-layout" :style="{ '--practice-footer-height': `${footerHeight}px` }">
    <div class="wrap" id="PracticeArea">
      <slot name="practice"></slot>
    </div>
    <div
      class="panel-wrap"
      :style="{ left: panelLeft }"
      :class="{ 'has-panel': settingStore.showPanel }"
      @click.self="settingStore.showPanel = false"
    >
      <slot name="panel"></slot>
    </div>
    <div ref="footerRef" class="footer-wrap">
      <p v-if="isTouch" class="keyboard-hint">{{ $t('english_keyboard_hint') }}</p>
      <slot name="footer"></slot>
    </div>
  </div>
</template>

<style scoped lang="scss">
.practice-layout {
  position: relative;
  display: flex;
  justify-content: center;
  min-height: 100dvh;
  min-width: 0;
  width: 100%;
}
.wrap {
  width: 100%;
  min-width: 0;
  max-width: 100%;
  box-sizing: border-box;
  padding: max(0.75rem, env(safe-area-inset-top, 0px)) 1rem calc(var(--practice-footer-height) + 1.25rem);
}
.footer-wrap {
  position: fixed;
  bottom: 0;
  left: calc(50% + var(--aside-width) / 2);
  transform: translateX(-50%);
  z-index: 900;
  width: max-content;
  max-width: calc(100vw - var(--aside-width) - 1.5rem);
  padding-bottom: env(safe-area-inset-bottom, 0px);
  box-sizing: border-box;
}
.keyboard-hint {
  box-sizing: border-box;
  margin: 0;
  padding: 0.4rem 0.75rem;
  border: 1px solid var(--color-line);
  border-radius: 0.75rem;
  background: var(--color-card-bg);
  color: var(--color-sub-text);
  font-size: 0.75rem;
  line-height: 1.5;
  text-align: center;
  overflow-wrap: anywhere;
}
.panel-wrap {
  position: fixed;
  top: 0.75rem;
  height: calc(100dvh - 1.5rem);
  z-index: 100;
}
@media (max-width: 1439px) {
  .panel-wrap {
    inset: 0 !important;
    height: 100dvh;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 1rem;
    box-sizing: border-box;
    pointer-events: none;
    z-index: var(--z-dropdown);
  }
  .panel-wrap.has-panel {
    background: var(--overlay-backdrop);
    pointer-events: auto;
  }
}
@media (max-width: 64rem) {
  .wrap {
    padding-inline: max(0.75rem, env(safe-area-inset-left, 0px));
  }
  .footer-wrap {
    left: 50%;
    width: calc(100% - 1rem);
    max-width: calc(100% - 1rem);
  }
}
</style>
