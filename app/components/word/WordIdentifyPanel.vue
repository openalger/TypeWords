<script setup lang="ts">
/**
 * WordIdentifyPanel — 自测 / WordTest UI
 *
 * 从 TypeWord 拆出，负责：
 * - 自评三按钮（认识/不认识/已掌握）+ 快捷键绑定
 * - WordTest 四选项选择 + 快捷键绑定
 * - 选择结果展示
 */
import type { Question, Word } from '@/core/types/types.ts'
import { getDefaultWord } from '@/core/types/func.ts'
import { ShortcutKey } from '@/core/types/enum.ts'
import { useSettingStore } from '@/core/stores/setting.ts'
import { useEvents, useEventsByWatch } from '@/core/utils/eventBus.ts'
import { BaseButton, Switch, ToastComponent, Tooltip } from '@/base'
import TranslationList from '@/components/word/TranslationList.vue'
import { useI18n } from 'vue-i18n'
import { useBaseStore } from '@/core/stores/base.ts'

const { t: $t } = useI18n()

interface IProps {
  word: Word
  question?: Question | null
}

const props = withDefaults(defineProps<IProps>(), {
  word: () => getDefaultWord(),
})

const emit = defineEmits<{
  know: []
  mastered: []
  unknown: []
  correct: []
  wrong: []
  quickMark: []
  complete: []
}>()

const store = useBaseStore()
const settingStore = useSettingStore()
let completeSelect = $ref(false)
let selectIndex = $ref(-1)

function know() {
  emit('know')
}

function mastered() {
  emit('mastered')
}

function unknown() {
  emit('unknown')
}

let isCorrect = $computed(() => selectIndex === props.question?.correctIndex)

function select(e: KeyboardEvent | MouseEvent, index: number) {
  if (completeSelect) return
  completeSelect = true
  selectIndex = index
  if (isCorrect) {
    emit('correct')
  } else {
    emit('wrong')
  }
}

useEvents([
  [ShortcutKey.KnowWord, know],
  [ShortcutKey.UnknownWord, unknown],
  [ShortcutKey.MasteredWord, mastered],
])
useEventsByWatch(
  [
    [ShortcutKey.SelfTestingChooseA, (e: KeyboardEvent) => select(e, 0)],
    [ShortcutKey.SelfTestingChooseB, (e: KeyboardEvent) => select(e, 1)],
    [ShortcutKey.SelfTestingChooseC, (e: KeyboardEvent) => select(e, 2)],
    [ShortcutKey.SelfTestingChooseD, (e: KeyboardEvent) => select(e, 3)],
  ],
  () => settingStore.showWordQuestion
)

const text = $computed(() => {
  if (!completeSelect) {
    return '选择答案，或直接拼写'
  } else {
    if (isCorrect) {
      return '按空格键继续'
    } else {
      return '请输入单词'
    }
  }
})
</script>

<template>
  <!-- 提示 Toast -->
  <div class="center mt-3" v-if="settingStore.showUsageTips">
    <ToastComponent
      :duration="0"
      :anim="false"
      :shadow="false"
      :message="text"
      :showClose="store.sdict.statistics.length > 2"
      @close="settingStore.showUsageTips = false"
    />
  </div>

  <div class="identify-actions mt-4 w-full">
    <div class="identify-buttons">
      <BaseButton
        :keyboard="`${$t('shortcut')}(${settingStore.shortcutKeyMap[ShortcutKey.KnowWord]})`"
        size="large"
        @click="know"
        >{{ $t('i_know') }}
      </BaseButton>
      <BaseButton
        type="info"
        :keyboard="`${$t('shortcut')}(${settingStore.shortcutKeyMap[ShortcutKey.UnknownWord]})`"
        size="large"
        @click="unknown"
        >{{ $t('i_dont_know') }}
      </BaseButton>
      <BaseButton
        type="info"
        :keyboard="`${$t('shortcut')}(${settingStore.shortcutKeyMap[ShortcutKey.MasteredWord]})`"
        size="large"
        @click="mastered"
        >已掌握
      </BaseButton>
    </div>

    <div class="identify-tools">
      <Tooltip help :aria-label="$t('help')">
        <IconFluentQuestionCircle20Regular class="identify-help" width="22" />
        <template #reference>
          <div class="p-1">
            <ul class="pl-4 my-0">
              <li>直接拼写：直接输入单词；开始输入后，该词会自动标记为 <span class="font-bold">“不认识”</span></li>
              <li>
                快速标记：{{
                  `${$t('shortcut')}(${settingStore.shortcutKeyMap[ShortcutKey.KnowWord]}/${settingStore.shortcutKeyMap[ShortcutKey.UnknownWord]}/${settingStore.shortcutKeyMap[ShortcutKey.MasteredWord]})`
                }}
                分别标记为“我认识 / 不认识 / 已掌握
              </li>
              <li>
                选择答案：按{{
                  `${$t('shortcut')}(${settingStore.shortcutKeyMap[ShortcutKey.SelfTestingChooseA]}/${settingStore.shortcutKeyMap[ShortcutKey.SelfTestingChooseB]}/${settingStore.shortcutKeyMap[ShortcutKey.SelfTestingChooseC]}/${settingStore.shortcutKeyMap[ShortcutKey.SelfTestingChooseD]})`
                }}，或点击 A～D
              </li>
              <li>批量标记：点击右侧按钮，可一次标记多个单词</li>
            </ul>
            <div class="opacity-50 flex items-center">
              <span>提示：快捷键可在设置中修改</span>
            </div>
          </div>
        </template>
      </Tooltip>

      <div class="flex gap-2 center">
        <Tooltip :title="`${settingStore.showWordQuestion ? '关闭' : '开启'}答案选项`">
          <Switch type="info" v-model="settingStore.showWordQuestion" />
        </Tooltip>
        <BaseButton type="text" keyboard="批量标记" aria-label="批量标记" @click="emit('quickMark')">
          <IconFluentMultiselectRtl20Regular />
        </BaseButton>
      </div>
    </div>
  </div>

  <template v-if="settingStore.showWordQuestion">
    <div class="line-white my-3"></div>

    <div class="flex flex-col gap-1.5 w-full">
      <div
        v-for="(value, index) in question?.candidates"
        class="flex gap-2 question cp"
        role="button"
        tabindex="0"
        @keydown.enter.prevent="(e: KeyboardEvent) => select(e as unknown as MouseEvent, index)"
        @keydown.space.prevent="(e: KeyboardEvent) => select(e as unknown as MouseEvent, index)"
        @click="(e: MouseEvent) => select(e, index)"
        :class="{
          'text-green-600 question-correct': completeSelect && index === question?.correctIndex,
          'text-red-600 question-wrong': completeSelect && index !== question?.correctIndex && index === selectIndex,
        }"
      >
        <BaseButton
          type="text"
          class="mt-1.5"
          :keyboard="`${$t('shortcut')}(${settingStore.shortcutKeyMap[[ShortcutKey.SelfTestingChooseA, ShortcutKey.SelfTestingChooseB, ShortcutKey.SelfTestingChooseC, ShortcutKey.SelfTestingChooseD][index]]})`"
        >
          {{ ['A', 'B', 'C', 'D'][index] }}
        </BaseButton>
        <div class="ml-2 min-w-0 break-words">
          <TranslationList :word="value.word" :showFull="completeSelect" />
          <div class="text-2xl" v-if="completeSelect">
            {{ value.word.word }}
          </div>
        </div>
      </div>
    </div>
  </template>
</template>
<style scoped lang="scss">
.identify-actions {
  position: relative;
  display: flex;
  justify-content: center;
  align-items: center;
  width: 100%;
}

.identify-buttons {
  display: flex;
  gap: 0.5rem;
  align-items: center;
  justify-content: center;
}

.identify-tools {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: space-between;
  pointer-events: none;

  > * {
    pointer-events: auto;
  }
}

.identify-help {
  opacity: 0.5;
  cursor: pointer;
  flex-shrink: 0;
}

@media (max-width: 768px) {
  .identify-actions {
    flex-direction: column;
    gap: 0.55rem;
    align-items: stretch;
  }

  .identify-buttons {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 0.4rem;
    width: 100%;
  }

  .identify-buttons :deep(.base-button) {
    width: 100%;
    min-width: 0;
    margin-left: 0 !important;
    padding: 0 0.25rem;
    height: 2.75rem;
    font-size: 0.82rem;
  }

  .identify-tools {
    position: static;
    width: 100%;
    padding: 0 0.15rem;
  }
}

.question {
  @apply rounded-lg px-3 pb-1;
  width: 100%;
  min-width: 0;
  min-height: 44px;
  box-sizing: border-box;
  background: transparent;
  transition:
    background-color 0.3s ease,
    box-shadow 0.3s ease;
}
.question-correct {
  background: color-mix(in srgb, var(--color-link) 10%, transparent);
  box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--color-link) 25%, transparent);
}
.question-wrong {
  background: var(--color-red-soft);
  box-shadow: inset 0 0 0 1px var(--color-red-strong);
}
@media (max-width: 22.5rem) {
  .identify-buttons {
    grid-template-columns: minmax(0, 1fr);
  }
  .identify-buttons :deep(.base-button) {
    font-size: 0.95rem;
  }
}
</style>
