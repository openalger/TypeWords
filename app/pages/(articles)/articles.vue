<script setup lang="ts">
import { BaseButton, BaseIcon, BasePage, DeleteIcon, PopConfirm, Progress, Toast } from '@/base'
import Book from '@/components/Book.vue'
import { APP_NAME, DICT_LIST } from '@/core/config/env.ts'
import { useBaseStore } from '@/core/stores/base.ts'
import { useRuntimeStore } from '@/core/stores/runtime.ts'
import { useSettingStore } from '@/core/stores/setting.ts'
import { getDefaultDict } from '@/core/types/func.ts'
import type { DictResource } from '@/core/types/types.ts'
import { _getDictDataByUrl, msToHourMinute, resourceWrap, total, useNav } from '@/core/utils'
import { useFetch } from '@vueuse/core'
import dayjs from 'dayjs'
import isBetween from 'dayjs/plugin/isBetween'
import isoWeek from 'dayjs/plugin/isoWeek'
import { watch } from 'vue'
import { useRouter } from 'vue-router'
import { DictType } from '@/core/types/enum.ts'
import { usePracticeArticlePersistence } from '@/core/composables/usePracticePersistence.ts'

dayjs.extend(isoWeek)
dayjs.extend(isBetween)

useSeoMeta({
  title: `英语文章跟打练习｜${APP_NAME}`,
  description: '在电脑上进行英语文章跟打、逐句精听和键盘输入练习，通过真实语境提升英语阅读、听力与拼写能力。',
  ogTitle: `英语文章跟打练习｜${APP_NAME}`,
  ogDescription: '使用英语文章跟打、逐句精听和键盘输入练习，在真实语境中提升英语能力。',
  twitterTitle: `英语文章跟打练习｜${APP_NAME}`,
  twitterDescription: '使用英语文章跟打、逐句精听和键盘输入练习，在真实语境中提升英语能力。',
})

const { nav } = useNav()
const base = useBaseStore()
const store = useBaseStore()
const settingStore = useSettingStore()
const router = useRouter()
const runtimeStore = useRuntimeStore()
let isSaveData = $ref(false)
const articlePersistence = usePracticeArticlePersistence()

watch(
  [() => store.load, () => runtimeStore.globalLoading],
  ([a, b]) => {
    if (a && !b) {
      init()
    }
  },
  { immediate: true }
)

async function onvisibilitychange() {
  if (!document.hidden) {
    //当页面可见时，检查是否需要从远程拉取数据
    const d = await articlePersistence.load()
    if (d) {
      isSaveData = true
    }
  }
}

onUnmounted(() => {
  document.removeEventListener('visibilitychange', onvisibilitychange)
})

async function init() {
  document.removeEventListener('visibilitychange', onvisibilitychange)
  document.addEventListener('visibilitychange', onvisibilitychange)
  let studyIndex = store.article.studyIndex
  if (studyIndex >= 1) {
    if (!store.sbook.custom && !store.sbook.articles.length) {
      let dictList = await fetch(resourceWrap(DICT_LIST.ARTICLE.ALL)).then(r => r.json())
      let dict = await _getDictDataByUrl(store.sbook, DictType.article)
      let r = dictList.find(v => [v.enName, v.id].includes(store.sbook.id))
      if (r) {
        store.article.bookList[studyIndex].articles = dict.articles
        store.article.bookList[studyIndex].id = r.id
        store.article.bookList[studyIndex].enName = r.enName
        store.article.bookList[studyIndex].cover = r.cover
        store.article.bookList[studyIndex].category = r.category
        store.article.bookList[studyIndex].tags = r.tags
        store.article.bookList[studyIndex].url = r.url
        store.article.bookList[studyIndex].description = r.description
        store.article.bookList[studyIndex].name = r.name
      } else {
        store.article.bookList[studyIndex] = dict
      }
      store.article.bookList[studyIndex].length = dict.articles.length
      let s = store.article.bookList[studyIndex]
      if (s.lastLearnIndex > s.length) {
        store.article.bookList[studyIndex].lastLearnIndex = s.length
        store.article.bookList[studyIndex].complete = true
        //todo 后续加上
        // await resetCacheData()
      }
    }
  }
  const d = await articlePersistence.load()
  if (d) {
    isSaveData = true
  }
}

function startStudy() {
  // console.log(store.sbook.articles[1])
  // genArticleSectionData(cloneDeep(store.sbook.articles[1]))
  // return
  if (base.sbook.id) {
    if (!base.sbook.articles.length) {
      return Toast.warning('没有文章可学习！')
    }
    window.umami?.track('startStudyArticle', {
      name: base.sbook.name,
      custom: base.sbook.custom,
      complete: base.sbook.complete,
      s: `name:${base.sbook.name},index:${base.sbook.lastLearnIndex},title:${base.sbook.articles[base.sbook.lastLearnIndex].title}`,
    })
    nav('/practice-articles/' + store.sbook.id)
  } else {
    window.umami?.track('no-book')
    Toast.warning('请先选择一本书籍')
  }
}

let isMultiple = $ref(false)
let selectIds = $ref([])

function handleBatchDel() {
  selectIds.forEach(id => {
    let r = base.article.bookList.findIndex(v => v.id === id)
    if (r !== -1) {
      if (base.article.studyIndex === r) {
        base.article.studyIndex = -1
      }
      if (base.article.studyIndex > r) {
        base.article.studyIndex--
      }
      base.article.bookList.splice(r, 1)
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

async function goBookDetail(val: DictResource) {
  runtimeStore.editDict = getDefaultDict(val)
  // nav('book',{id: val.id})
  nav('/book/' + val.id)
}

const totalSpend = $computed(() => {
  if (base.sbook.statistics?.length) {
    return msToHourMinute(total(base.sbook.statistics, 'spend'))
  }
  return 0
})
const todayTotalSpend = $computed(() => {
  if (base.sbook.statistics?.length) {
    return msToHourMinute(
      total(
        base.sbook.statistics.filter(v => dayjs(v.startDate).isSame(dayjs(), 'day')),
        'spend'
      )
    )
  }
  return 0
})

const totalDay = $computed(() => {
  if (base.sbook.statistics?.length) {
    return new Set(base.sbook.statistics.map(v => dayjs(v.startDate).format('YYYY-MM-DD'))).size
  }
  return 0
})

const weekList = $computed(() => {
  const list = Array(7).fill(false)

  // 获取本周的起止时间
  const startOfWeek = dayjs().startOf('isoWeek') // 周一
  const endOfWeek = dayjs().endOf('isoWeek') // 周日

  store.sbook.statistics?.forEach(item => {
    const date = dayjs(item.startDate)
    if (date.isBetween(startOfWeek, endOfWeek, null, '[]')) {
      let idx = date.day()
      // dayjs().day() 0=周日, 1=周一, ..., 6=周六
      // 需要转换为 0=周一, ..., 6=周日
      if (idx === 0) {
        idx = 6 // 周日放到最后
      } else {
        idx = idx - 1 // 其余前移一位
      }
      list[idx] = true
    }
  })
  return list
})

const { data: recommendBookList, isFetching } = useFetch(resourceWrap(DICT_LIST.ARTICLE.RECOMMENDED)).json()
</script>

<template>
  <BasePage>
    <div class="card home-hero">
      <div class="hero-grid">
        <div class="book-preview">
          <Book
            v-if="base.sbook.id"
            :is-add="false"
            quantifier="篇"
            :item="base.sbook"
            :show-progress="false"
            @click="goBookDetail(base.sbook)"
          />
          <Book v-else :is-add="true" @click="router.push('/book-list')" />
          <div class="min-w-0" v-if="base.sbook.id">
            <div class="eyebrow">{{ $t('articles') }}</div>
            <button type="button" class="dict-title" @click="goBookDetail(base.sbook)">{{ base.sbook.name }}</button>
            <div class="text-xs muted mt-1">
              {{ base.sbook?.lastLearnIndex || 0 }} / {{ base.sbook?.length || 0 }} 篇
            </div>
          </div>
        </div>

        <div class="article-task">
          <div class="section-head">
            <div class="flex items-center gap-2.5 min-w-0">
              <div class="icon-tile">
                <IconFluentBookLetter20Regular />
              </div>
              <div class="title">{{ $t('this_week_record') }}</div>
            </div>
            <button type="button" class="text-link" @click="router.push('/book-list')">
              {{ $t('change_book') }}
            </button>
          </div>

          <div class="week-row">
            <div v-for="(item, i) in weekList" :key="i" class="week-day" :class="{ active: item }">
              {{ i + 1 }}
            </div>
          </div>

          <div class="stats-grid">
            <div class="stat2">
              <div class="num">{{ todayTotalSpend }}</div>
              <div class="txt">{{ $t('today_study_time') }}</div>
            </div>
            <div class="stat2">
              <div class="num">{{ totalDay }}</div>
              <div class="txt">{{ $t('total_study_days') }}</div>
            </div>
            <div class="stat2">
              <div class="num">{{ totalSpend }}</div>
              <div class="txt">{{ $t('total_study_time') }}</div>
            </div>
          </div>

          <div class="article-actions">
            <Progress
              class="flex-1 min-w-0"
              size="large"
              :percentage="base.currentBookProgress"
              :format="() => `${base.sbook?.lastLearnIndex || 0}/${base.sbook?.length || 0}篇`"
              :show-text="true"
            ></Progress>
            <BaseButton size="large" @click="startStudy" :disabled="!base.sbook.name">
              <div class="flex items-center gap-2 justify-center w-full">
                <span class="line-height-[2]">{{ isSaveData ? $t('continue_learning') : $t('start_learning') }}</span>
                <IconFluentArrowCircleRight16Regular class="text-xl" />
              </div>
            </BaseButton>
          </div>
        </div>
      </div>
    </div>

    <div class="card">
      <div class="section-head">
        <div class="title">{{ $t('my_books') }}</div>
        <div class="section-actions">
          <PopConfirm title="确认删除所有选中书籍？" @confirm="handleBatchDel" v-if="selectIds.length">
            <BaseIcon class="del" :title="$t('delete')">
              <DeleteIcon />
            </BaseIcon>
          </PopConfirm>

          <button
            type="button"
            class="text-link"
            v-if="base.article.bookList.length > 1"
            @click="
              () => {
                isMultiple = !isMultiple
                selectIds = []
              }
            "
          >
            {{ isMultiple ? $t('cancel') : $t('manage_books') }}
          </button>
          <button type="button" class="text-link" @click="nav('/book/new', { isAdd: true })">
            {{ $t('create_personal_book') }}
          </button>
        </div>
      </div>
      <div class="book-grid mt-4">
        <Book
          :is-add="false"
          :is-user="true"
          quantifier="篇"
          :item="item"
          :checked="selectIds.includes(item.id)"
          @check="() => toggleSelect(item)"
          :show-checkbox="isMultiple && j >= 1"
          v-for="(item, j) in base.article.bookList"
          :key="item.id"
          @click="goBookDetail(item)"
        />
        <Book :is-add="true" @click="router.push('/book-list')" />
      </div>
    </div>

    <div class="card" v-loading="isFetching">
      <div class="section-head">
        <div class="title">{{ $t('recommend') }}</div>
        <div class="section-actions">
          <button type="button" class="text-link" @click="router.push('/book-list')">{{ $t('more') }}</button>
        </div>
      </div>

      <div class="book-grid mt-4">
        <Book
          :is-add="false"
          quantifier="篇"
          :item="item as any"
          v-for="(item, j) in recommendBookList"
          :key="item.id"
          @click="goBookDetail(item as any)"
        />
      </div>
    </div>
  </BasePage>
</template>

<style scoped lang="scss">
.home-hero {
  padding: 0;
  overflow: hidden;
}

.hero-grid {
  position: relative;
  z-index: 1;
  display: grid;
  grid-template-columns: minmax(0, 0.8fr) minmax(0, 1.4fr);
  gap: var(--content-gap);
  padding: clamp(1rem, 2.5vw, 1.75rem);
}

.book-preview {
  display: flex;
  align-items: flex-start;
  gap: 1rem;
  min-width: 0;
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
  font-size: clamp(1.25rem, 2vw, 1.55rem);
  font-weight: 800;
  line-height: 1.25;
  color: var(--color-main-text);
  letter-spacing: -0.02em;
  overflow-wrap: anywhere;

  &:hover {
    color: var(--color-accent-strong);
  }
}

.article-task {
  display: flex;
  flex-direction: column;
  gap: 0.85rem;
  padding: 0 0 0 1.5rem;
  border-radius: 0;
  background: transparent;
  border: none;
  border-left: 1px solid var(--color-line);
  min-width: 0;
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

  &:hover {
    opacity: 0.75;
  }
}

.week-row {
  display: grid;
  grid-template-columns: repeat(7, minmax(0, 1fr));
  gap: 0.4rem;
}

.week-day {
  width: 100%;
  aspect-ratio: 1;
  border-radius: 0.75rem;
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: var(--font-display);
  font-size: 0.8rem;
  font-weight: 800;
  color: var(--color-sub-text);
  background: var(--color-card-bg);
  border: 2px solid var(--color-line);

  &.active {
    color: #163500;
    background: var(--color-accent);
    border-color: var(--color-accent-2);
  }
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 0.75rem;
}

.stat2 {
  display: flex;
  flex-direction: column;
  gap: 0.2rem;
  padding: 0.8rem;
  border-radius: 0.9rem;
  background: var(--bg-card-secend);
  border: none;
  min-width: 0;

  .num {
    font-family: var(--font-display);
    font-size: 1.35rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    color: var(--color-main-text);
    line-height: 1.2;
    overflow-wrap: anywhere;
  }

  .txt {
    font-size: 0.75rem;
    font-weight: 600;
    color: var(--color-sub-text);
    line-height: 1.35;
  }
}

.article-actions {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin-top: auto;
  flex-wrap: wrap;
  > * {
    flex: 1 1 12rem;
    min-width: 0;
  }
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
  .article-task {
    border-left: none;
    border-top: 1px solid var(--color-line);
    padding: 1.25rem 0 0;
  }
}

@media (max-width: 768px) {
  .hero-grid {
    padding: 1rem;
    gap: 1rem;
  }

  .book-preview {
    align-items: center;
  }

  .article-task {
    padding: 1rem 0 0;
  }

  .stats-grid {
    gap: 0.5rem;
  }

  .stat2 {
    padding: 0.65rem;

    .num {
      font-size: 1.1rem;
    }

    .txt {
      font-size: 0.68rem;
    }
  }

  .article-actions {
    flex-direction: column;
    align-items: stretch;
    > * {
      flex-basis: auto;
    }

    :deep(.base-button) {
      width: 100%;
    }
  }

  .book-grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 0.85rem 0.65rem;
  }
}

@media (max-width: 480px) {
  .stats-grid {
    grid-template-columns: minmax(0, 1fr);
    gap: 0.5rem;
  }
  .stat2 {
    flex-direction: row;
    align-items: center;
    justify-content: space-between;
    gap: 0.5rem;
    padding: 0.65rem 0;
    .num {
      order: 1;
      font-size: 1.05rem;
      white-space: nowrap;
    }
    .txt {
      font-size: 0.85rem;
    }
  }
  .book-preview :deep(.book-item) {
    --book-width: 6.5rem;
    flex-shrink: 0;
  }

  .book-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 0.75rem 0.5rem;
  }
}
</style>
