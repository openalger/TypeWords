<script setup lang="ts">
import { useBaseStore } from '@/core/stores/base.ts'
import { useRouter } from 'vue-router'
import {
  BaseButton,
  BaseIcon,
  BasePage,
  Calendar,
  DeleteIcon,
  Dialog,
  OptionButton,
  PopConfirm,
  Progress,
  Switch,
  Toast,
  Tooltip,
} from '@/base'
import {
  _getAccomplishDate,
  _getDictDataByUrl,
  _nextTick,
  debounce,
  getShufflePracticeWords,
  isMobile,
  loadJsLib,
  msToHourMinute,
  resourceWrap,
  type ShufflePracticeSetting,
  total,
  useNav,
} from '@/core/utils'
import type { DictResource, Statistics } from '@/core/types/types.ts'
import { onMounted, onUnmounted, watch } from 'vue'
import { useRuntimeStore } from '@/core/stores/runtime.ts'
import Book from '@/components/Book.vue'
import { getDefaultDict } from '@/core/types/func.ts'
import PracticeSettingDialog from '@/components/word/PracticeSettingDialog.vue'
import ChangeLastPracticeIndexDialog from '@/components/word/ChangeLastPracticeIndexDialog.vue'
import { useSettingStore } from '@/core/stores/setting.ts'
import { useFetch } from '@vueuse/core'
import {
  APP_NAME,
  DICT_LIST,
  LIB_JS_URL,
  Old_Host,
  Origin,
  TourConfig,
  WordPracticeModeNameMap,
  WordPracticeModeUrlMap,
} from '@/core/config/env.ts'
import PracticeWordListDialog from '@/components/word/PracticeWordListDialog.vue'
import ShufflePracticeSettingDialog from '@/components/word/ShufflePracticeSettingDialog.vue'
import { flushStatToStore } from '@/core/composables/usePracticePersistence'
import { useDataSyncPersistence } from '@/core/composables/useDataSyncPersistence'
import { WordPracticeMode } from '@/core/types/enum.ts'
import {
  type PracticeWordCache,
  UnsupportedPracticeCacheVersionError,
  usePracticeWordPersistence,
} from '@/core/composables/practice-words/practice-word-session.ts'
import dayjs from 'dayjs'
import { getActiveCustomFlowId, getUserFlow } from '@/core/composables/practice-words/practice-flow-runtime.ts'
import { createStudyTask } from '@/core/composables/practice-words/study-task.ts'
import { withAppBaseURL } from '@/core/utils/base-url'

definePageMeta({
  alias: ['/'],
})

const store = useBaseStore()
const settingStore = useSettingStore()
const wordPersistence = usePracticeWordPersistence()
const dataSync = useDataSyncPersistence()
const router = useRouter()
const { nav } = useNav()
const runtimeStore = useRuntimeStore()
let loading = $ref(true)
let isSaveData = $ref(false)
let unsupportedCacheVersion = false

async function loadPracticeCache() {
  try {
    return await wordPersistence.load()
  } catch (error) {
    if (!(error instanceof UnsupportedPracticeCacheVersionError)) throw error
    unsupportedCacheVersion = true
    Toast.error('练习缓存来自更高版本，请升级后再继续')
    return null
  }
}

const shouldShowDialogPracticeMode = [WordPracticeMode.Shuffle, WordPracticeMode.ShuffleWordsTest]

useSeoMeta({
  title: `在线背单词与英语打字练习｜${APP_NAME}`,
  description: '在电脑上选择 CET-4、CET-6、考研、GRE、IELTS 等词库，通过键盘跟打、拼写和科学间隔复习高效背单词。',
  ogTitle: `在线背单词与英语打字练习｜${APP_NAME}`,
  ogDescription: '在电脑上用键盘打字背单词，支持 50+ 词库和科学间隔复习。',
  twitterTitle: `在线背单词与英语打字练习｜${APP_NAME}`,
  twitterDescription: '在电脑上用键盘打字背单词，支持 50+ 词库和科学间隔复习。',
})

let practiceData = $ref<PracticeWordCache>({
  taskWords: {
    new: [],
    review: [],
  },
} as any)
let dueReviewCount = $ref(0)

function refreshStudyTask() {
  const result = createStudyTask()
  practiceData.taskWords = result.taskWords
  dueReviewCount = result.dueReviewCount
  return result
}

function toggleAutoAddRandomReview(enabled: boolean) {
  settingStore.autoAddRandomReviewWhenNoDue = enabled
  const result = refreshStudyTask()
  if (!enabled) return
  if (result.randomReviewCount > 0) {
    Toast.success(`已将 ${result.randomReviewCount} 个随机复习词加入本次学习`)
  } else {
    Toast.warning('暂无单词可以复习，先学习一些新词后再来看看吧')
  }
}

const effectiveReviewRatio = $computed(() => {
  const dict = store.sdict
  const isEnd = dict.length !== 1 && dict.lastLearnIndex >= dict.length - 1
  return isEnd ? settingStore.wordReviewRatio || 1 : settingStore.wordReviewRatio
})

const reviewWordLimit = $computed(() => {
  return Math.max(0, Math.floor(store.sdict.perDayStudyNumber * effectiveReviewRatio))
})

const reviewWordTip = $computed(() => {
  const dailyGoal = store.sdict.perDayStudyNumber
  const actualCount = practiceData?.taskWords?.review?.length ?? 0
  const rule = `复习词来自记忆曲线中今天及以前到期的已学单词，并会排除本组新词、已掌握词和已忽略词。“${effectiveReviewRatio} 倍”只决定数量上限：每日新词目标 ${dailyGoal} × ${effectiveReviewRatio}，本组最多安排 ${reviewWordLimit} 个。\n`

  if (isSaveData) {
    return `${rule}当前是已生成的未完成任务，共安排 ${actualCount} 个复习词；\n实际数量取决于任务生成时符合条件的到期词，不会用未到期词补足。`
  }
  if (reviewWordLimit === 0) {
    return `${rule}当前数量上限为 0，因此本组不安排复习词。`
  }
  if (dueReviewCount === 0 && actualCount > 0) {
    return `${rule}当前没有到期复习词，已按“加入随机复习”设置从已学单词中随机加入 ${actualCount} 个。`
  }
  if (actualCount < reviewWordLimit) {
    return `${rule}当前只有 ${actualCount} 个符合条件的到期词，因此本组安排 ${actualCount} 个，不会用未到期词补足。`
  }
  return `${rule}当前本组安排 ${actualCount} 个，已达到数量上限。`
})

async function resetCacheData() {
  if (unsupportedCacheVersion) return
  isSaveData && flushStatToStore(practiceData.statStoreData)
  isSaveData = false
  practiceData.practiceData = null
  practiceData.statStoreData = null
  practiceData.sessionSnapshot = undefined
  await wordPersistence.clear()
}

// runtimeStore.globalLoading练习界面，退出时会调用一个保存，可能会卡住。当调用完成再init
//  immediate: true 比 onUmMounted 先执行，只能延时执行
watch(
  [() => store.load, () => runtimeStore.globalLoading],
  debounce(([a, b]) => {
    if (a && !b) {
      init()
      _nextTick(async () => {
        const Shepherd = await loadJsLib('Shepherd', LIB_JS_URL.SHEPHERD)
        const tour = new Shepherd.Tour(TourConfig)
        tour.on('cancel', () => {
          localStorage.setItem('tour-guide', '1')
        })
        tour.addStep({
          id: 'step1',
          text: '点击这里选择一本词典开始学习',
          attachTo: {
            element: '#step1',
            on: 'bottom',
          },
          buttons: [
            {
              text: `下一步（1/${TourConfig.total}）`,
              action() {
                tour.next()
                router.push('/dict-list')
              },
            },
          ],
        })
        const r = localStorage.getItem('tour-guide')
        if (settingStore.first && !r && !isMobile()) tour.start()
      }, 500)
    }
  }),
  { immediate: true }
)

async function onvisibilitychange() {
  if (!document.hidden) {
    //当页面可见时，检查是否需要从缓存恢复
    const d = await loadPracticeCache()
    if (d) {
      practiceData = d
      isSaveData = true
    }
  }
}

function withTimeout<T>(promise: Promise<T>, ms = 15000): Promise<T> {
  return Promise.race([promise, new Promise<T>((_, reject) => setTimeout(() => reject(new Error('请求超时')), ms))])
}

async function init() {
  document.removeEventListener('visibilitychange', onvisibilitychange)
  document.addEventListener('visibilitychange', onvisibilitychange)

  try {
    let studyIndex = store.word.studyIndex
    if (studyIndex >= 3) {
      if (!store.sdict.custom && !store.sdict.words.length) {
        let dictList = await withTimeout(fetch(resourceWrap(DICT_LIST.WORD.ALL)).then(r => r.json()))
        let dict = await withTimeout(_getDictDataByUrl(store.sdict))
        let r = dictList.find(v => [v.enName, v.id].includes(store.sdict.id))
        if (r) {
          store.word.bookList[studyIndex].words = dict.words
          store.word.bookList[studyIndex].id = r.id
          store.word.bookList[studyIndex].enName = r.enName
          store.word.bookList[studyIndex].cover = r.cover
          store.word.bookList[studyIndex].category = r.category
          store.word.bookList[studyIndex].tags = r.tags
          store.word.bookList[studyIndex].url = r.url
          store.word.bookList[studyIndex].description = r.description
          store.word.bookList[studyIndex].name = r.name
        } else {
          store.word.bookList[studyIndex] = dict
        }
        store.word.bookList[studyIndex].length = dict.words.length
        let s = store.word.bookList[studyIndex]
        if (s.lastLearnIndex > s.length) {
          store.word.bookList[studyIndex].lastLearnIndex = s.length
          store.word.bookList[studyIndex].complete = true
          await resetCacheData()
        }
      }
    }

    if (!practiceData?.taskWords.new.length && store.sdict.words.length) {
      const d = await loadPracticeCache()
      if (d) {
        practiceData = d
        isSaveData = true
      } else if (!unsupportedCacheVersion) {
        refreshStudyTask()
      }
    }
  } catch (error) {
    console.error('[words] init failed', error)
    Toast.error('词典加载失败，请检查网络后重试')
  } finally {
    loading = false
  }
}

async function startPractice(practiceMode: WordPracticeMode, resetCache: boolean = false): Promise<void> {
  if (unsupportedCacheVersion) {
    Toast.error('当前客户端无法读取这份练习缓存，请升级后再继续')
    return
  }
  if (practiceMode === WordPracticeMode.Custom) {
    const activeCustomFlowId = getActiveCustomFlowId()
    if (!activeCustomFlowId || !getUserFlow(activeCustomFlowId)) {
      Toast.warning('请先创建并激活一个自定义流程')
      router.push('/practice-flow-editor')
      return
    }
  }
  if (resetCache) await resetCacheData()

  if (shouldShowDialogPracticeMode.includes(practiceMode) && !isSaveData) {
    editingWordPracticeMode = practiceMode
    showShufflePracticeSettingDialog = true
    return
  }

  if (store.sdict.id) {
    if (!store.sdict.words.length) {
      Toast.warning('没有单词可学习！')
      return
    }

    settingStore.wordPracticeMode = practiceMode

    window.umami?.track('startStudyWord', {
      name: store.sdict.name,
      index: String(store.sdict.lastLearnIndex),
      perDayStudyNumber: String(store.sdict.perDayStudyNumber),
      custom: store.sdict.custom,
      complete: store.sdict.complete,
      wordPracticeMode: String(settingStore.wordPracticeMode),
    })
    //把是否是第一次设置为false
    if (settingStore.first) settingStore.first = false
    nav(WordPracticeModeUrlMap[practiceMode] + '/' + store.sdict.id, {}, practiceData)
  } else {
    window.umami?.track('no-dict')
    Toast.warning('请先选择一本词典')
  }
}

function freePractice() {
  startPractice(WordPracticeMode.Free, settingStore.wordPracticeMode !== WordPracticeMode.Free)
}

function systemPractice() {
  const currentMode = settingStore.wordPracticeMode
  const isFree = currentMode === WordPracticeMode.Free
  startPractice(isFree ? WordPracticeMode.System : currentMode, isFree)
}

let editingWordPracticeMode = $ref(0)

let showPracticeSettingDialog = $ref(false)
let showShufflePracticeSettingDialog = $ref(false)
let showChangeLastPracticeIndexDialog = $ref(false)
let showPracticeWordListDialog = $ref(false)

type StudyDayRow = Statistics & { dictName: string }

let showStudyDayDialog = $ref(false)
let selectedStudyDateKey = $ref('')
let studyDayRecords = $ref<StudyDayRow[]>([])

const allWordStatistics = $computed(() => store.word.bookList.flatMap(book => book.statistics ?? []))

const cacheSpendMs = $computed(() => practiceData.statStoreData?.spend ?? 0)

const todayDateKey = $computed(() => dayjs().format('YYYY-MM-DD'))

/**
 * 缓存记录中每一天对应的学习毫秒数 Map<'YYYY-MM-DD', spendMs>
 * 有 segments 时按片段精确分组，否则退回到 startDate + spend 整体归一天
 */
const cacheDaySpendMap = $computed((): Map<string, number> => {
  const st = practiceData.statStoreData
  const map = new Map<string, number>()
  if (!st?.spend) return map
  if (Array.isArray(st.segments) && st.segments.length > 0) {
    for (const [segStart, segEnd] of st.segments) {
      const key = dayjs(segStart).format('YYYY-MM-DD')
      map.set(key, (map.get(key) ?? 0) + (segEnd - segStart))
    }
  } else {
    // 老数据 / 无 segments：全部归到 startDate 那天
    map.set(dayjs(st.startDate).format('YYYY-MM-DD'), st.spend)
  }
  return map
})

const todayCacheMs = $computed(() => cacheDaySpendMap.get(todayDateKey) ?? 0)

const calendarHighlightDates = $computed(() => {
  const set = new Set<string>()
  for (const s of allWordStatistics) {
    set.add(dayjs(s.startDate).format('YYYY-MM-DD'))
  }
  // 把缓存记录中所有出现过的天都高亮（支持跨天）
  for (const key of cacheDaySpendMap.keys()) {
    set.add(key)
  }
  return [...set]
})

/** 已落库统计总毫秒（全 bookList） */
const persistedTotalMs = $computed(() => total(allWordStatistics, 'spend'))

const totalSpend = $computed(() => {
  const sum = persistedTotalMs + cacheSpendMs
  if (!sum) return 0
  return msToHourMinute(sum)
})

const todayTotalSpend = $computed(() => {
  const todayPersistedMs = total(
    allWordStatistics.filter(v => dayjs(v.startDate).isSame(dayjs(), 'day')),
    'spend'
  )
  const sum = todayPersistedMs + todayCacheMs
  if (!sum) return 0
  return msToHourMinute(sum)
})

const totalDay = $computed(() => {
  const set = new Set(allWordStatistics.map(v => dayjs(v.startDate).format('YYYY-MM-DD')))
  // 把缓存记录中所有出现过的天都计入（支持跨天）
  for (const key of cacheDaySpendMap.keys()) {
    set.add(key)
  }
  return set.size
})

const studyDayDialogTitle = $computed(() =>
  selectedStudyDateKey ? `${dayjs(selectedStudyDateKey).format('YYYY年M月D日')} 学习记录` : ''
)

function isStudyDayKeyToday(dateKey: string) {
  return dateKey === dayjs().format('YYYY-MM-DD')
}

function onSelectCalendarDate(dateKey: string) {
  selectedStudyDateKey = dateKey
  const rows: StudyDayRow[] = []
  for (const book of store.word.bookList) {
    for (const stat of book.statistics ?? []) {
      if (dayjs(stat.startDate).format('YYYY-MM-DD') === dateKey) {
        rows.push({ ...stat, dictName: book.name })
      }
    }
  }
  const st = practiceData.statStoreData
  // 缓存记录跨天时，只要该天在 cacheDaySpendMap 中有记录就展示
  if (st?.spend && cacheDaySpendMap.has(dateKey)) {
    const daySpend = cacheDaySpendMap.get(dateKey)!
    const cacheKeys = [...cacheDaySpendMap.keys()]
    const keyIdx = cacheKeys.indexOf(dateKey)
    const isMultiDay = cacheKeys.length > 1
    // 推算该天在整次练习中的角色（练习未结束，最后一天标为"学习中"而非"学习结束"）
    let sessionRole: StudyDayRow['sessionRole']
    if (!isMultiDay) {
      sessionRole = 'single'
    } else if (keyIdx === 0) {
      sessionRole = 'start'
    } else if (keyIdx === cacheKeys.length - 1) {
      sessionRole = 'middle' // 最后一天仍在进行中，用 middle 表示
    } else {
      sessionRole = 'middle'
    }
    rows.push({
      ...st,
      spend: daySpend,
      new: st.newWordNumber,
      review: st.reviewWordNumber,
      dictName: store.sdict.name,
      sessionRole,
    })
  }
  if (!rows.length) return Toast.info('无学习记录')
  studyDayRecords = rows
  showStudyDayDialog = true
}

async function goDictDetail(val: DictResource) {
  if (!val.id) return nav('dict-list')
  runtimeStore.editDict = getDefaultDict(val)
  nav('/dict', {})
}

let isManageDict = $ref(false)
let selectIds = $ref([])

async function handleBatchDel() {
  selectIds.forEach(id => {
    let r = store.word.bookList.findIndex(v => v.id === id)
    if (r !== -1) {
      if (store.word.studyIndex === r) {
        store.word.studyIndex = -1
      }
      if (store.word.studyIndex > r) {
        store.word.studyIndex--
      }
      store.word.bookList.splice(r, 1)
    }
  })
  selectIds = []
  Toast.success('删除成功！')
}

function toggleSelect(item) {
  let rIndex = selectIds.findIndex(v => v === item.id)
  if (rIndex > -1) {
    selectIds.splice(rIndex, 1)
  } else {
    selectIds.push(item.id)
  }
}

const progressTextLeft = $computed(() => {
  if (store.sdict.complete) return '已学完，进入总复习阶段'
  return '当前进度：已学' + store.currentStudyProgress + '%'
})

function check(cb: Function) {
  if (!store.sdict.id) {
    Toast.warning('请先选择一本词典')
  } else {
    runtimeStore.editDict = getDefaultDict(store.sdict)
    cb()
  }
}

async function savePracticeSetting() {
  await resetCacheData()
  await store.changeDict(runtimeStore.editDict)
  refreshStudyTask()
  Toast.success('修改成功')
}

async function onShufflePracticeSettingOk(setting: ShufflePracticeSetting) {
  await dataSync.saveDictState()
  await resetCacheData()
  settingStore.wordPracticeMode = editingWordPracticeMode

  window.umami?.track('startStudyWord', {
    name: store.sdict.name,
    index: store.sdict.lastLearnIndex,
    perDayStudyNumber: store.sdict.perDayStudyNumber,
    custom: store.sdict.custom,
    complete: store.sdict.complete,
    wordPracticeMode: settingStore.wordPracticeMode,
  })

  const result = getShufflePracticeWords(store.sdict.words, setting, store.getIgnoreWordsSet())
  practiceData.taskWords.review = result.words
  nav(
    WordPracticeModeUrlMap[editingWordPracticeMode] + '/' + store.sdict.id,
    {},
    {
      ...practiceData,
      total: result.words.length,
      shuffleRange: result.range,
    }
  )
}

async function saveLastPracticeIndex(e) {
  runtimeStore.editDict.lastLearnIndex = e
  showChangeLastPracticeIndexDialog = false
  await resetCacheData()
  await store.changeDict(runtimeStore.editDict)
  refreshStudyTask()
  Toast.success('修改成功')
}

const { data: recommendDictList, isFetching } = useFetch(resourceWrap(DICT_LIST.WORD.RECOMMENDED)).json()

const currentDictCover = $computed(() => {
  const cover = store.sdict?.cover
  return cover ? withAppBaseURL(cover) : ''
})

const systemPracticeText = $computed(() => {
  if (settingStore.wordPracticeMode === WordPracticeMode.Free) {
    return '开始学习'
  } else if (settingStore.wordPracticeMode === WordPracticeMode.Custom) {
    return isSaveData ? '继续自定义练习' : '开始自定义练习'
  } else {
    return isSaveData
      ? '继续' + WordPracticeModeNameMap[settingStore.wordPracticeMode]
      : '开始' + WordPracticeModeNameMap[settingStore.wordPracticeMode]
  }
})

let isOldHost = $ref(false)
onMounted(() => {
  isOldHost = window.location.host === Old_Host
})

onUnmounted(() => {
  document.removeEventListener('visibilitychange', onvisibilitychange)
})
</script>

<template>
  <BasePage>
    <div class="my-100 text-4xl font-bold text-red" v-if="isOldHost">
      已启用新域名
      <a class="mr-4" :href="`${Origin}/words?from_old_site=1`">{{ Origin }}</a
      >当前 2study.top 域名将在 7 月 3 号停止使用
    </div>

    <div class="card home-hero">
      <div class="hero-grid">
        <section class="current-dict">
          <div class="flex items-start gap-3">
            <div class="dict-thumb" v-if="currentDictCover">
              <img :src="currentDictCover" :alt="store.sdict.name || ''" />
            </div>
            <div class="icon-tile" v-else>
              <IconFluentBookNumber20Filled />
            </div>
            <div class="min-w-0 flex-1">
              <div class="eyebrow">{{ $t('words') }}</div>
              <button type="button" @click="goDictDetail(store.sdict)" class="dict-title">
                {{ store.sdict.name || $t('no_dict_selected') }}
              </button>
            </div>
          </div>

          <template v-if="store.sdict.id">
            <div class="mt-4">
              <div class="flex items-center justify-between gap-3 text-xs muted mb-2">
                <span v-opacity="store.sdict.id && store.sdict.lastLearnIndex < store.sdict.length">
                  {{ $t('estimated_completion') }}：{{
                    _getAccomplishDate(
                      store.sdict.words.length - store.sdict.lastLearnIndex,
                      store.sdict.perDayStudyNumber
                    )
                  }}
                </span>
                <span class="font-semibold color-main whitespace-nowrap">
                  {{ store.sdict?.lastLearnIndex }} / {{ store.sdict.length }} 词
                </span>
              </div>
              <Progress size="large" :percentage="store.currentStudyProgress" :show-text="false"></Progress>
              <div class="flex items-center justify-between gap-3 mt-2 text-xs muted">
                <span>{{ progressTextLeft }}</span>
                <span class="font-semibold color-main">{{ store.currentStudyProgress }}%</span>
              </div>
            </div>
            <div class="flex items-center mt-4 gap-2 flex-wrap">
              <BaseButton type="info" size="small" @click="router.push('/dict-list')">
                <div class="center gap-1.5">
                  <IconFluentArrowSwap20Regular />
                  <span>{{ $t('dictionary_nav') }}</span>
                </div>
              </BaseButton>
              <PopConfirm
                :disabled="!isSaveData"
                title="当前存在未完成的学习任务，修改会重新生成学习任务，是否继续？"
                @confirm="check(() => (showChangeLastPracticeIndexDialog = true))"
              >
                <BaseButton type="info" size="small" v-if="store.sdict.id">
                  <div class="center gap-1.5">
                    <IconFluentSlideTextTitleEdit20Regular />
                    <span>{{ $t('change_progress') }}</span>
                  </div>
                </BaseButton>
              </PopConfirm>
            </div>
          </template>

          <div class="empty-dict" v-else>
            <div class="text-base md:text-lg font-semibold">{{ $t('select_dict_to_start') }}</div>
            <BaseButton id="step1" type="primary" size="large" @click="router.push('/dict-list')">
              <div class="center gap-1.5">
                <IconFluentAdd16Regular />
                <span>{{ $t('select_dict') }}</span>
              </div>
            </BaseButton>
          </div>
        </section>

        <section class="task-panel" :class="!store.sdict.id && 'is-disabled'">
          <div class="task-head">
            <div class="flex items-center gap-2.5 min-w-0">
              <div class="icon-tile amber">
                <IconFluentStar20Filled />
              </div>
              <div class="min-w-0">
                <div class="task-title">{{ isSaveData ? $t('last_task') : $t('today_task') }}</div>
                <div class="text-xs muted mt-0.5" v-if="store.sdict.id">
                  {{ $t('daily_goal') }} ·
                  <span class="font-semibold color-main">{{ store.sdict.perDayStudyNumber }}</span>
                  {{ $t('words_count') }}
                </div>
              </div>
            </div>
            <div class="flex items-center gap-2 shrink-0" v-if="store.sdict.id">
              <button type="button" class="text-link" @click="showPracticeWordListDialog = true">
                {{ $t('word_list') }}
              </button>
              <PopConfirm
                :disabled="!isSaveData"
                title="当前存在未完成的学习任务，修改会重新生成学习任务，是否继续？"
                @confirm="check(() => (showPracticeSettingDialog = true))"
              >
                <BaseButton type="info" size="small">{{ $t('change') }}</BaseButton>
              </PopConfirm>
            </div>
          </div>

          <div class="task-stats">
            <div class="task-stat">
              <div class="num">{{ practiceData?.taskWords?.new?.length ?? 0 }}</div>
              <div class="txt">{{ $t('new_words') }}</div>
            </div>
            <div class="task-stat">
              <div class="num">
                {{ practiceData?.taskWords?.review?.length ?? 0 }}
                <span class="num-hint" v-if="!practiceData?.taskWords?.review?.length">(暂无到期词)</span>
              </div>
              <div class="txt flex center gap-1">
                <span>{{ $t('review') }}</span>
                <Tooltip help :aria-label="$t('help')">
                  <IconFluentQuestionCircle20Regular width="16" />
                  <template #reference>
                    <div class="whitespace-pre-wrap">{{ reviewWordTip }}</div>
                  </template>
                </Tooltip>
              </div>
              <div class="review-switch" v-if="!isSaveData && dueReviewCount === 0">
                <span>加入随机复习</span>
                <Switch :model-value="settingStore.autoAddRandomReviewWhenNoDue" @change="toggleAutoAddRandomReview" />
              </div>
            </div>
          </div>

          <div class="task-actions btn-no-margin">
            <OptionButton class="flex-1 primary-btn" :disabled="!store.sdict.id || loading">
              <BaseButton
                size="large"
                type="primary"
                :disabled="!store.sdict.id"
                :loading="loading"
                @click="systemPractice"
              >
                <div class="flex items-center gap-2">
                  <span class="line-height-[2]">{{ systemPracticeText }}</span>
                  <IconFluentArrowCircleRight16Regular class="text-xl" />
                </div>
              </BaseButton>
              <template #options>
                <BaseButton
                  type="info"
                  class="w-full"
                  v-if="
                    settingStore.wordPracticeMode !== WordPracticeMode.System &&
                    settingStore.wordPracticeMode !== WordPracticeMode.Free
                  "
                  @click="startPractice(WordPracticeMode.System, true)"
                >
                  {{ $t('smart_learning') }}
                </BaseButton>

                <BaseButton
                  type="info"
                  class="w-full"
                  v-if="settingStore.wordPracticeMode !== WordPracticeMode.Review"
                  :disabled="!practiceData?.taskWords?.review?.length"
                  @click="startPractice(WordPracticeMode.Review, true)"
                >
                  {{ $t('review') }}
                </BaseButton>
                <BaseButton
                  type="info"
                  class="w-full"
                  v-if="settingStore.wordPracticeMode !== WordPracticeMode.Shuffle"
                  :disabled="store.sdict.lastLearnIndex < 10 && !store.sdict.complete"
                  @click="startPractice(WordPracticeMode.Shuffle, true)"
                >
                  {{ $t('random_review') }}
                </BaseButton>
                <BaseButton
                  type="info"
                  class="w-full"
                  v-if="settingStore.wordPracticeMode !== WordPracticeMode.ReviewWordsTest"
                  :disabled="store.sdict.lastLearnIndex < 10 && !store.sdict.complete"
                  @click="startPractice(WordPracticeMode.ReviewWordsTest, true)"
                >
                  {{ $t('words') }}{{ $t('test') }}
                </BaseButton>
                <BaseButton
                  type="info"
                  class="w-full"
                  v-if="settingStore.wordPracticeMode !== WordPracticeMode.ShuffleWordsTest"
                  :disabled="store.sdict.lastLearnIndex < 10 && !store.sdict.complete"
                  @click="startPractice(WordPracticeMode.ShuffleWordsTest, true)"
                >
                  {{ $t('random_words_test') }}
                </BaseButton>
              </template>
            </OptionButton>

            <BaseButton
              class="flex-1"
              :type="settingStore.wordPracticeMode === WordPracticeMode.Free ? 'primary' : 'info'"
              size="large"
              :loading="loading"
              @click="freePractice()"
            >
              <div class="flex items-center gap-2">
                <span class="line-height-[2]">
                  {{
                    settingStore.wordPracticeMode === WordPracticeMode.Free && isSaveData
                      ? $t('continue_free_practice')
                      : $t('free_practice')
                  }}
                </span>
                <IconStreamlineColorPenDrawFlat class="text-xl" />
              </div>
            </BaseButton>
          </div>
        </section>
      </div>
    </div>

    <div class="card stats-card">
      <div class="stats-left">
        <div class="section-head">
          <div class="title">统计</div>
        </div>
        <div class="stats-grid">
          <div class="stat2">
            <div class="stat-icon blue"><IconFluentClock20Regular /></div>
            <div class="num">{{ todayTotalSpend }}</div>
            <div class="txt">{{ $t('today_study_time') }}</div>
          </div>
          <div class="stat2">
            <div class="stat-icon green"><IconFluentTarget20Regular /></div>
            <div class="num">{{ totalDay }}</div>
            <div class="txt">{{ $t('total_study_days') }}</div>
          </div>
          <div class="stat2">
            <div class="stat-icon amber"><IconFluentSparkle20Regular /></div>
            <div class="num">{{ totalSpend }}</div>
            <div class="txt">{{ $t('total_study_time') }}</div>
          </div>
        </div>
      </div>
      <div class="calendar-wrap">
        <Calendar
          :highlighted-dates="calendarHighlightDates"
          @select-date="onSelectCalendarDate"
          :weekHeaderTitle="$t('this_week_record')"
        >
        </Calendar>
      </div>
    </div>

    <div class="card">
      <div class="section-head">
        <div class="title">{{ $t('my_dictionaries') }}</div>
        <div class="section-actions">
          <PopConfirm title="确认删除所有选中词典？" @confirm="handleBatchDel" v-if="selectIds.length">
            <BaseIcon class="del" :title="$t('delete')">
              <DeleteIcon />
            </BaseIcon>
          </PopConfirm>

          <button
            type="button"
            class="text-link"
            v-if="store.word.bookList.length > 3"
            @click="
              () => {
                isManageDict = !isManageDict
                selectIds = []
              }
            "
          >
            {{ isManageDict ? $t('cancel') : $t('manage_dict') }}
          </button>
          <button type="button" class="text-link" @click="nav('/dict', { isAdd: true })">
            {{ $t('create_personal_dict') }}
          </button>
        </div>
      </div>
      <div class="book-grid mt-4">
        <Book
          :is-add="false"
          quantifier="词"
          :item="item"
          :checked="selectIds.includes(item.id)"
          @check="() => toggleSelect(item)"
          :show-checkbox="isManageDict && j >= 3"
          v-for="(item, j) in store.word.bookList"
          :key="item.id"
          @click="goDictDetail(item)"
        />
        <Book :is-add="true" @click="router.push('/dict-list')" />
      </div>
    </div>

    <div class="card" v-loading="isFetching">
      <div class="section-head">
        <div class="title">{{ $t('recommend') }}</div>
        <div class="section-actions">
          <button type="button" class="text-link" @click="router.push('/dict-list')">{{ $t('more') }}</button>
        </div>
      </div>

      <div class="book-grid mt-4">
        <Book
          :is-add="false"
          quantifier="词"
          :item="item as any"
          v-for="(item, j) in recommendDictList"
          :key="item.id"
          @click="goDictDetail(item as any)"
        />
      </div>
    </div>
  </BasePage>

  <PracticeSettingDialog
    :show-left-option="false"
    v-model="showPracticeSettingDialog"
    :onConfirm="savePracticeSetting"
  />

  <ChangeLastPracticeIndexDialog v-model="showChangeLastPracticeIndexDialog" @ok="saveLastPracticeIndex" />

  <PracticeWordListDialog :data="practiceData?.taskWords" v-model="showPracticeWordListDialog" />

  <ShufflePracticeSettingDialog
    v-model="showShufflePracticeSettingDialog"
    :onConfirm="onShufflePracticeSettingOk"
    :wordPracticeMode="editingWordPracticeMode"
  />

  <Dialog v-model="showStudyDayDialog" :title="studyDayDialogTitle" :footer="false" :padding="true">
    <div
      v-if="!studyDayRecords.length && !(isStudyDayKeyToday(selectedStudyDateKey) && todayCacheMs > 0)"
      class="text-gray-500 py-6 text-center"
    >
      当日无学习记录
    </div>
    <ul v-if="studyDayRecords.length" class="study-day-list max-h-70vh overflow-y-auto space-y-3">
      <li v-for="(row, idx) in studyDayRecords" :key="idx" class="border-b border-gray-200 pb-3 last:border-0">
        <div class="flex items-center gap-2">
          <span class="font-medium">{{ row.dictName }}</span>
          <span
            v-if="row.sessionRole && row.sessionRole !== 'single'"
            class="text-xs px-1.5 py-0.5 rounded-full"
            :class="{
              'bg-green-100 text-green-700': row.sessionRole === 'start',
              'bg-blue-100 text-blue-700': row.sessionRole === 'middle',
              'bg-orange-100 text-orange-700': row.sessionRole === 'end',
            }"
          >
            {{ { start: '学习开始', middle: '学习中', end: '学习结束' }[row.sessionRole] }}
          </span>
        </div>
        <div class="text-sm text-gray-600 mt-1">
          时长 {{ msToHourMinute(row.spend) }} · 新学 {{ row.new }} · 复习 {{ row.review }} · 错词 {{ row.wrong }}
          <template v-if="row.total"> · 共 {{ row.total }} 词</template>
        </div>
      </li>
    </ul>
  </Dialog>
</template>

<style scoped lang="scss">
.home-hero {
  padding: 0;
  overflow: visible;
}

.hero-grid {
  position: relative;
  z-index: 1;
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1.05fr);
  gap: var(--content-gap);
  padding: clamp(1rem, 2.5vw, 1.75rem);
}

.current-dict {
  display: flex;
  flex-direction: column;
  justify-content: flex-start;
  gap: 0.25rem;
  padding: 0.35rem 0.25rem;
  min-width: 0;
}

.dict-thumb {
  width: 3.75rem;
  aspect-ratio: 5 / 7;
  border-radius: 0.8rem;
  overflow: hidden;
  flex-shrink: 0;
  border: 2px solid var(--color-line);
  border-bottom-width: 4px;
  background: var(--bg-book);

  img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
  }
}

.eyebrow {
  display: inline-flex;
  align-items: center;
  width: fit-content;
  padding: 0.15rem 0.55rem;
  border-radius: 999px;
  background: var(--color-accent-soft);
  color: var(--color-accent-strong);
  font-size: 0.7rem;
  font-weight: 800;
  margin-bottom: 0.35rem;
}

.dict-title {
  display: block;
  max-width: 100%;
  text-align: left;
  background: transparent;
  border: none;
  padding: 0;
  cursor: pointer;
  font-family: var(--font-display);
  font-size: clamp(1.3rem, 2.2vw, 1.65rem);
  font-weight: 800;
  line-height: 1.25;
  color: var(--color-main-text);
  letter-spacing: -0.02em;
  overflow-wrap: anywhere;

  &:hover {
    color: var(--color-accent-strong);
  }
}

.empty-dict {
  margin-top: 1.25rem;
  padding: 1.25rem;
  border-radius: 1.1rem;
  background: var(--bg-card-secend);
  border: 2px dashed var(--color-line);
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  gap: 0.85rem;
}

.empty-dict-icon {
  width: 3rem;
  height: 3rem;
  border-radius: 1rem;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--color-accent-soft);
  color: var(--color-accent);
  font-size: 1.4rem;
}

.task-panel {
  background: transparent;
  border: none;
  border-left: 1px solid var(--color-line);
  border-radius: 0;
  padding: 0 0 0 1.5rem;
  display: flex;
  flex-direction: column;
  gap: 0.9rem;
  min-width: 0;

  &.is-disabled {
    .task-stats,
    .task-actions {
      opacity: 0.55;
    }
  }
}

.task-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  flex-wrap: wrap;
}

.task-title {
  font-family: var(--font-display);
  font-size: 1.1rem;
  font-weight: 800;
  letter-spacing: -0.01em;
  color: var(--color-main-text);
}

.task-stats {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0.75rem;
}

.task-stat {
  background: var(--bg-card-secend);
  border: none;
  border-radius: 0.9rem;
  padding: 1rem 0.75rem;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 0.25rem;
  min-height: 6rem;
  text-align: center;

  &:nth-child(2) .num {
    color: var(--color-orange-strong);
  }

  .num {
    font-family: var(--font-display);
    font-size: 2rem;
    font-weight: 800;
    line-height: 1;
    color: var(--color-accent-strong);
    letter-spacing: -0.03em;
    display: flex;
    align-items: baseline;
    justify-content: center;
    gap: 0.35rem;
    flex-wrap: wrap;
  }

  .txt {
    font-size: 0.85rem;
    color: var(--color-sub-text);
    font-weight: 600;
  }

  .num-hint {
    font-size: 0.68rem;
    font-weight: 400;
    color: var(--color-sub-text);
  }
}

.review-switch {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.4rem;
  margin-top: 0.35rem;
  font-size: 0.68rem;
  font-weight: 600;
  color: var(--color-sub-text);
}

.task-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
  margin-top: auto;
  align-items: stretch;

  > * {
    flex: 1 1 11rem;
    min-width: 0;
  }

  :deep(.option-button) {
    flex: 1 1 11rem;
    min-width: 0;
  }
}

.section-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  flex-wrap: wrap;
}

.section-actions {
  display: flex;
  align-items: center;
  gap: 0.85rem;
  flex-wrap: wrap;
}

.text-link {
  background: transparent;
  border: none;
  padding: 0.35rem 0.25rem;
  min-height: 44px;
  white-space: nowrap;
  cursor: pointer;
  color: var(--color-accent-strong);
  font-family: var(--font-display);
  font-size: 0.82rem;
  font-weight: 800;
  transition: opacity 0.15s ease;

  &:hover {
    opacity: 0.75;
  }
}

.stats-card {
  display: flex;
  flex-direction: row;
  gap: 1.5rem;
}

.stats-left {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 0.85rem;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 0.75rem;
}

.stat2 {
  position: relative;
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  padding: 0.9rem;
  border-radius: 1rem;
  background: var(--bg-card-secend);
  border: none;
  min-width: 0;

  .num {
    font-family: var(--font-display);
    font-size: 1.45rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    color: var(--color-main-text);
    line-height: 1.2;
    overflow-wrap: anywhere;
    font-variant-numeric: tabular-nums;
  }

  .txt {
    font-size: 0.85rem;
    font-weight: 600;
    color: var(--color-sub-text);
    line-height: 1.35;
  }

  .stat-icon {
    width: 2rem;
    height: 2rem;
    border-radius: 0.65rem;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 0.2rem;

    svg {
      width: 1.05rem;
      height: 1.05rem;
    }

    &.blue {
      background: var(--color-blue-soft);
      color: var(--color-blue-strong);
    }

    &.green {
      background: var(--color-accent-soft);
      color: var(--color-accent-strong);
    }

    &.amber {
      background: var(--color-yellow-soft);
      color: var(--color-orange-strong);
    }
  }
}

.calendar-wrap {
  flex: 0 1 24rem;
  display: flex;
  align-items: center;
  padding-left: 1.25rem;
  border-left: 2px solid var(--color-line);
  min-width: 0;
}

.book-grid {
  --book-width: 100%;
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(min(100%, 9.5rem), 1fr));
  gap: 1.1rem 0.95rem;
}

@media (max-width: 1024px) {
  .hero-grid {
    grid-template-columns: minmax(0, 1fr);
  }

  .task-panel {
    border-left: none;
    border-top: 1px solid var(--color-line);
    padding: 1.25rem 0 0;
  }

  .stats-card {
    flex-direction: column;
  }

  .calendar-wrap {
    border-left: none;
    border-top: 1px solid var(--color-line);
    padding-left: 0;
    padding-top: 1rem;
    flex-basis: auto;
  }
}

@media (max-width: 768px) {
  .hero-grid {
    padding: 1rem;
    gap: 1rem;
  }

  .current-dict {
    padding: 0;
  }

  .dict-thumb {
    width: 3.25rem;
  }

  .task-panel {
    padding: 1rem 0 0;
  }

  .task-stats {
    gap: 0.55rem;
  }

  .task-stat {
    padding: 0.7rem;
    min-height: 5.4rem;

    .num {
      font-size: 1.7rem;
    }
  }

  .stats-grid {
    gap: 0.5rem;
  }

  .stat2 {
    padding: 0.7rem;

    .num {
      font-size: 1.2rem;
    }

    .txt {
      font-size: 0.7rem;
    }

    .stat-icon {
      width: 1.6rem;
      height: 1.6rem;
    }
  }

  .calendar-wrap {
    width: 100%;
  }

  .book-grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 0.85rem 0.65rem;
  }
}

@media (max-width: 640px) {
  .task-actions {
    flex-direction: column;
    > * {
      flex-basis: auto;
      width: 100%;
    }
    :deep(.option-button) {
      flex: none;
    }
  }
}

@media (max-width: 480px) {
  .task-actions {
    gap: 0.45rem;
  }

  .stats-grid {
    grid-template-columns: minmax(0, 1fr);
    gap: 0.6rem;
  }
  .stat2 {
    display: grid;
    grid-template-columns: 2rem minmax(0, 1fr) auto;
    align-items: center;
    gap: 0.5rem;
    padding: 0.65rem 0.75rem;
    .stat-icon {
      margin: 0;
    }
    .num {
      grid-column: 3;
      grid-row: 1;
      font-size: 1.05rem;
      white-space: nowrap;
    }
    .txt {
      grid-column: 2;
      grid-row: 1;
      font-size: 0.8rem;
    }
  }

  .book-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 0.75rem 0.5rem;
  }
}
</style>
