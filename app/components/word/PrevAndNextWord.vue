<script setup lang="ts">
import type { Word } from '@/core/types/types.ts'
import type { PracticeData } from '@/core/composables/practice-words/practice-word-session.ts'
import { ShortcutKey } from '@/core'
import { Tooltip } from '@/base'
import { useSettingStore } from '@/core/stores/setting.ts'

const props = defineProps<{
  data: PracticeData
  isWordMasked: boolean
}>()

const emit = defineEmits<{
  prev: []
  next: [val: boolean]
  openNotice: []
}>()

const prevWord: Word | null = $computed(() => {
  return props.data.words?.[props.data.index - 1] ?? null
})
const nextWord: Word | null = $computed(() => {
  return props.data.words?.[props.data.index + 1] ?? null
})

const settingStore = useSettingStore()
</script>

<template>
  <!--        前后单词-->
  <div class="near-word-nav" v-if="settingStore.showNearWord">
    <Tooltip :title="`上一个(${settingStore.shortcutKeyMap[ShortcutKey.Previous]})`">
      <button type="button" class="near-word" @click="emit('prev')" v-if="prevWord">
        <IconFluentArrowLeft16Regular class="arrow" width="22" />
        <span class="word">{{ prevWord.word }}</span>
      </button>
    </Tooltip>

    <button type="button" class="near-word" v-if="settingStore.showConflictNotice2" @click="emit('openNotice')">
      <IconFluentQuestionCircle20Regular />
      <span>无法输入？</span>
    </button>

    <Tooltip :title="`下一个(${settingStore.shortcutKeyMap[ShortcutKey.Next]})`">
      <button type="button" class="near-word near-next" @click="emit('next', false)" v-if="nextWord">
        <span class="word" :class="isWordMasked && 'word-shadow'">{{ nextWord.word }}</span>
        <IconFluentArrowRight16Regular class="arrow" width="22" />
      </button>
    </Tooltip>
  </div>
</template>

<style scoped lang="scss">
.near-word-nav {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 0.5rem;
  width: 100%;
  min-height: 44px;
}
.near-word {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  min-width: 0;
  min-height: 44px;
  max-width: 45%;
  padding: 0.4rem 0.65rem;
  border: none;
  border-radius: var(--radius-control);
  background: var(--color-third);
  color: var(--color-sub-text);
  cursor: pointer;
  font-size: 0.9rem;
}
.near-word .word {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.near-word svg {
  flex-shrink: 0;
}
.near-next {
  margin-left: auto;
}
</style>
