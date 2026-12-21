<script setup lang="ts">
import { usePracticeStore } from '@/core/stores/practice.ts'
import { useSettingStore } from '@/core/stores/setting.ts'
import type { PracticeData } from '@/core/composables/practice-words/practice-word-session.ts'
import { ShortcutKey } from '@/core/types/enum.ts'
import type { PracticeFlowConfig, PracticeFlowCursor } from '@/core/composables/practice-words/practice-flow-types.ts'
import { BaseIcon, Tooltip } from '@/base'
import SettingDialog from '@/components/setting/SettingDialog.vue'
import VolumeSettingMiniDialog from '@/components/word/VolumeSettingMiniDialog.vue'
import StageProgress from '@/components/StageProgress.vue'
import { useI18n } from 'vue-i18n'
import {
  useInjectedDisplayActions,
  useInjectedDisplayPolicy,
} from '@/core/composables/practice-words/usePracticeDisplayPolicy.ts'
import { computed, type Ref } from 'vue'
import { getPracticeFlowDisplayState } from '@/core/composables/practice-words/practice-flow-display.ts'
import { focusPracticeKeyboard } from '@/core/hooks/event'
import { useMediaQuery } from '@vueuse/core'

const statStore = usePracticeStore()
const settingStore = useSettingStore()
const { t: $t } = useI18n()
const displayActions = useInjectedDisplayActions()
const effective = useInjectedDisplayPolicy()
const isTouch = useMediaQuery('(pointer: coarse)', { ssrWidth: 1024 })

const emit = defineEmits<{
  skipStep: []
}>()

let practiceData = inject<PracticeData>('practiceData')
const activeCursor = inject<Ref<PracticeFlowCursor>>('practiceFlowCursor')!
const activeFlowConfig = inject<Ref<PracticeFlowConfig>>('practiceFlowConfig')!
const bumpPracticeTimerActivity = inject<(() => void) | undefined>('bumpPracticeTimerActivity', undefined)

function onTimerRowClick() {
  if (statStore.timerPaused) {
    statStore.resumeTimer()
    bumpPracticeTimerActivity?.()
  } else {
    statStore.pauseTimer('manual')
  }
}

function format(val: number, suffix: string = '', check: number = -1) {
  return val === check ? '-' : val + suffix
}

const flowDisplay = computed(() =>
  getPracticeFlowDisplayState({
    config: activeFlowConfig.value,
    cursor: activeCursor.value,
    wordIndex: practiceData.index,
    wordCount: practiceData.words.length,
    translate: $t,
  })
)
const status = computed(() => flowDisplay.value.status)
const stages = computed(() => flowDisplay.value.stages)
const showSkipStep = computed(() => flowDisplay.value.showSkipStep)
</script>

<template>
  <div class="footer">
    <div class="footer-controls">
      <BaseIcon v-if="isTouch" :title="$t('open_keyboard')" @click="focusPracticeKeyboard">
        <IconFluentKeyboard20Regular />
      </BaseIcon>
      <button
        type="button"
        class="footer-collapse"
        :aria-label="settingStore.showToolbar ? $t('collapse') : $t('expand')"
        :aria-expanded="settingStore.showToolbar"
        @click="settingStore.showToolbar = !settingStore.showToolbar"
      >
        <IconFluentChevronDown20Regular :class="{ 'rotate-180': !settingStore.showToolbar }" aria-hidden="true" />
      </button>
    </div>

    <div class="bottom" v-if="settingStore.showToolbar">
      <StageProgress :stages="stages" />

      <div class="toolbar-row">
        <div class="stat">
          <div class="row">
            <Tooltip title="进度 / 错误数 / 单词数">
              <div class="shrink-0">
                <span> {{ practiceData.index + 1 }}</span> /
                <span class="color-red"> {{ format(practiceData.wrongWords.length, '', 0) }}</span> /
                <span>{{ practiceData.words.length }}</span>
              </div>
            </Tooltip>
            <div class="line"></div>
            <div class="name">{{ status }}</div>
          </div>
          <div class="row">
            <Tooltip title="点击可暂停或恢复学习计时">
              <button
                type="button"
                class="num timer-button"
                :aria-label="statStore.timerPaused ? $t('play') : $t('pause')"
                @click="onTimerRowClick"
              >
                <template v-if="statStore.timerPaused">
                  <IconFluentPause20Regular width="18" height="18" class="inline-block align-middle" />
                </template>
                <template v-else> {{ Math.floor(statStore.spend / 1000 / 60) }} {{ $t('minutes') }} </template>
              </button>
            </Tooltip>
            <div class="line"></div>
            <div class="name">{{ $t('time') }}</div>
          </div>
          <div class="row">
            <Tooltip title="总错词数 | 总词数">
              <div class="num">{{ format(practiceData.allWrongWords.length, '', 0) }} | {{ statStore.total }}</div>
            </Tooltip>
            <div class="line"></div>
            <div class="name">{{ $t('total_words') }}</div>
          </div>
        </div>
        <div id="toolbar-icons">
          <NuxtLink to="/" class="practice-exit" :aria-label="$t('back_to_home')"
            ><IconFluentHome20Regular aria-hidden="true"
          /></NuxtLink>
          <SettingDialog type="word" />

          <VolumeSettingMiniDialog />

          <BaseIcon
            v-if="showSkipStep"
            @click="emit('skipStep')"
            :title="`${$t('skip_to_next_stage')}(${settingStore.shortcutKeyMap[ShortcutKey.NextStep]})`"
          >
            <IconFluentArrowRight16Regular />
          </BaseIcon>

          <BaseIcon
            @click="displayActions.toggleDictation()"
            :title="`${$t('toggle_dictation_mode')}(${settingStore.shortcutKeyMap[ShortcutKey.ToggleDictation]})`"
          >
            <IconFluentEyeOff16Regular v-if="effective.isWordMasked" />
            <IconFluentEye16Regular v-else />
          </BaseIcon>

          <BaseIcon
            :title="`${$t('toggle_translation')}(${settingStore.shortcutKeyMap[ShortcutKey.ToggleShowTranslate]})`"
            @click="displayActions.toggleTranslate()"
          >
            <IconPhTranslate v-if="effective.isShowTranslate" />
            <IconFluentTranslateOff16Regular v-else />
          </BaseIcon>

          <BaseIcon
            @click="settingStore.showPanel = !settingStore.showPanel"
            :title="`${$t('word_list')}(${settingStore.shortcutKeyMap[ShortcutKey.TogglePanel]})`"
          >
            <IconFluentTextListAbcUppercaseLtr20Regular />
          </BaseIcon>
        </div>
      </div>
    </div>
    <div class="progress-wrap" v-if="!settingStore.showToolbar">
      <span class="shrink-0">{{ status }}</span>
      <StageProgress :stages="stages" />
      <Tooltip title="进度 / 错误数 / 单词数">
        <div class="shrink-0">
          <span> {{ practiceData.index + 1 }}</span> /
          <span class="color-red"> {{ format(practiceData.wrongWords.length, '', 0) }}</span> /
          <span>{{ practiceData.words.length }}</span>
        </div>
      </Tooltip>
    </div>
  </div>
</template>

<style scoped lang="scss">
.footer {
  position: relative;
  flex-shrink: 0;
  width: min(var(--toolbar-width), 60rem);
  max-width: 100%;
}
.footer-controls {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 0.5rem;
}
.footer-collapse {
  display: grid;
  place-items: center;
  width: 44px;
  height: 36px;
  margin: 0;
  padding: 0;
  border: 1px solid var(--color-line);
  border-bottom: none;
  border-radius: 0.75rem 0.75rem 0 0;
  background: var(--color-card-bg);
  color: var(--color-sub-text);
  cursor: pointer;
}
.footer-collapse svg {
  width: 1.1rem;
  height: 1.1rem;
}
.bottom {
  padding: 0.6rem 0.85rem;
  border: 1px solid var(--color-line);
  border-radius: 1rem 1rem 0 0;
  background: var(--color-second);
}
.toolbar-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1rem;
  margin-top: 0.5rem;
}
.stat {
  display: flex;
  align-items: center;
  gap: 1rem;
  min-width: 0;
  flex: 1;
}
.stat .row {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  min-width: 0;
  gap: 0.2rem;
  color: var(--color-sub-text);
  font-size: 0.85rem;
  font-variant-numeric: tabular-nums;
}
.stat .line {
  width: 100%;
  height: 1px;
  border: none;
  background: var(--color-line);
}
.stat .name {
  font-size: 0.75rem;
  overflow-wrap: anywhere;
}
.timer-button {
  border: none;
  padding: 0;
  background: transparent;
  color: var(--color-main-text);
  font: inherit;
  cursor: pointer;
}
#toolbar-icons {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  justify-content: flex-end;
  gap: 0.3rem;
}
.practice-exit {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 44px;
  height: 44px;
  box-sizing: border-box;
  border-radius: var(--radius-control);
  color: var(--color-main-text);
}
.practice-exit:hover {
  background: var(--color-third);
}
.practice-exit svg {
  width: 1.25rem;
  height: 1.25rem;
}
.progress-wrap {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.75rem;
  padding: 0.6rem 0.85rem;
  border: 1px solid var(--color-line);
  border-radius: 1rem 1rem 0 0;
  background: var(--color-card-bg);
  color: var(--color-sub-text);
  font-size: 0.8rem;
}
@media (max-width: 64rem) {
  .footer {
    width: 100%;
  }
}
@media (max-width: 40rem) {
  .bottom {
    padding: 0.5rem 0.6rem;
  }
  .toolbar-row {
    flex-direction: column;
    align-items: stretch;
    gap: 0.5rem;
  }
  .stat {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 0.5rem;
  }
  .stat .row {
    align-items: center;
    text-align: center;
  }
  #toolbar-icons {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 0.3rem;
  }
  #toolbar-icons > :deep(*) {
    width: 100%;
    min-width: 0;
  }
  #toolbar-icons :deep(.icon-wrapper) {
    width: 100%;
    min-height: 44px;
    border-radius: 0.65rem;
    background: var(--color-third);
  }
  .practice-exit {
    width: 100%;
    background: var(--color-third);
  }
  .footer-collapse {
    height: 44px;
  }
}
</style>
