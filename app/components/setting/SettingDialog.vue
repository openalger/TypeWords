<script setup lang="ts">
import { defineAsyncComponent } from 'vue'
import { BaseIcon } from '@/base'
import CommonSetting from './CommonSetting.vue'
import WordSetting from './WordSetting.vue'
import ArticleSetting from './ArticleSetting.vue'
import SoundSetting from './SoundSetting.vue'
import { useDisableEventListener } from '@/core/hooks/event'

const Dialog = defineAsyncComponent(() => import('@/base/dialog/Dialog.vue'))

const props = defineProps<{
  type: 'article' | 'word'
  /** 外部传入时直接打开到指定 tab（3 = 音效设置） */
  initialTab?: number
}>()

const emit = defineEmits<{
  (e: 'open'): void
}>()

let tabIndex = $ref(props.type === 'word' ? 1 : 2)
let show = $ref(false)

useDisableEventListener(() => show)

/** 供外部调用：打开弹框并跳转到音效设置 tab */
function openSoundTab() {
  tabIndex = 3
  show = true
}

defineExpose({ openSoundTab })
</script>

<template>
  <Dialog v-model="show" :title="$t('settings')" padding>
    <div class="setting text-lg w-200 h-[60vh] text-md flex flex-col">
      <div class="dialog-settings-layout">
        <div class="left">
          <div class="tabs">
            <button
              type="button"
              class="tab"
              :class="tabIndex === 1 && 'active'"
              @click="tabIndex = 1"
              v-if="type === 'word'"
            >
              <IconFluentTextUnderlineDouble20Regular width="20" />
              <span>{{ $t('word_settings') }}</span>
            </button>
            <button
              type="button"
              class="tab"
              :class="tabIndex === 2 && 'active'"
              @click="tabIndex = 2"
              v-if="type === 'article'"
            >
              <IconFluentBookLetter20Regular width="20" />
              <span>{{ $t('article_settings') }}</span>
            </button>
            <button type="button" class="tab" :class="tabIndex === 0 && 'active'" @click="tabIndex = 0">
              <IconFluentSettings20Regular width="20" />
              <span>{{ $t('general_settings') }}</span>
            </button>
            <button type="button" class="tab" :class="tabIndex === 3 && 'active'" @click="tabIndex = 3">
              <IconClarityVolumeUpLine width="20" />
              <span>{{ $t('sound_settings') }}</span>
            </button>
          </div>
        </div>
        <div class="content">
          <CommonSetting v-if="tabIndex === 0" />
          <WordSetting v-if="tabIndex === 1" />
          <ArticleSetting v-if="tabIndex === 2" />
          <SoundSetting v-if="tabIndex === 3" />
        </div>
      </div>
    </div>
  </Dialog>
  <BaseIcon
    :title="$t('settings')"
    @click="
      () => {
        show = true
        tabIndex = props.initialTab ?? (props.type === 'word' ? 1 : 2)
      }
    "
  >
    <IconFluentSettings20Regular />
  </BaseIcon>
</template>

<style scoped lang="scss">
.setting {
  width: min(52rem, 100%);
  height: 65dvh;
  min-height: 0;
}
.dialog-settings-layout {
  display: flex;
  flex: 1;
  min-height: 0;
  min-width: 0;
}
.left {
  flex: 0 0 11rem;
  min-width: 0;
  padding-right: 0.75rem;
  border-right: 1px solid var(--color-line);
}
.tabs {
  display: flex;
  flex-direction: column;
  gap: 0.4rem;
}
.tab {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  min-height: 44px;
  width: 100%;
  box-sizing: border-box;
  padding: 0.5rem;
  border: none;
  border-radius: var(--radius-control);
  background: transparent;
  color: var(--color-sub-text);
  font: inherit;
  font-size: 0.85rem;
  text-align: left;
  cursor: pointer;
}
.tab svg {
  flex-shrink: 0;
}
.tab.active,
.tab:hover {
  background: var(--color-accent-soft);
  color: var(--color-accent-strong);
}
.content {
  flex: 1;
  min-width: 0;
  min-height: 0;
  overflow: auto;
  overscroll-behavior: contain;
  padding-inline: 1rem;
}
@media (max-width: 40rem) {
  .dialog-settings-layout {
    flex-direction: column;
  }
  .left {
    flex-basis: auto;
    border-right: none;
    padding: 0 0 0.65rem;
    border-bottom: 1px solid var(--color-line);
  }
  .tabs {
    flex-direction: row;
    flex-wrap: wrap;
    gap: 0.3rem;
  }
  .tab {
    width: auto;
    flex: 1 1 7rem;
    white-space: nowrap;
    justify-content: center;
  }
  .content {
    padding-inline: 0;
  }
}
</style>
