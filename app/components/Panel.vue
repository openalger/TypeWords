<script setup lang="ts">
import { computed, provide } from 'vue'
import { useSettingStore } from '@/core/stores/setting'
import { BaseIcon } from '@/base'
import { ShortcutKey } from '@/core/types'

const settingStore = useSettingStore()
let tabIndex = $ref(0)
provide(
  'tabIndex',
  computed(() => tabIndex)
)
</script>
<template>
  <Transition name="fade">
    <div class="panel anim" v-bind="$attrs" v-show="settingStore.showPanel">
      <header class="flex justify-between items-center gap-2 py-3 px-space">
        <div class="color-main min-w-0 break-words">
          <slot name="title"></slot>
        </div>
        <BaseIcon
          :title="`${$t('close')}(${settingStore.shortcutKeyMap[ShortcutKey.TogglePanel]})`"
          @click="settingStore.showPanel = false"
          ><IconFluentDismiss20Regular
        /></BaseIcon>
      </header>
      <div class="flex-1 overflow-auto min-h-0 min-w-0">
        <slot></slot>
      </div>
    </div>
  </Transition>
</template>
<style scoped lang="scss">
.panel {
  display: flex;
  flex-direction: column;
  width: var(--panel-width);
  max-width: 100%;
  height: 100%;
  min-width: 0;
  min-height: 0;
  box-sizing: border-box;
  border: 1px solid var(--color-line);
  border-radius: 1rem;
  background: var(--color-second);
}
.panel header {
  flex-shrink: 0;
  padding-inline: 0.75rem;
  border-bottom: 1px solid var(--color-line);
}
@media (max-width: 1439px) {
  .panel {
    width: min(28rem, 100%) !important;
    height: min(46rem, calc(100dvh - 2rem));
    overscroll-behavior: contain;
  }
}
</style>
