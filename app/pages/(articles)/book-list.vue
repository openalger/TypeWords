<script setup lang="ts">
import { resourceWrap, useNav } from '@/core/utils'
import { BaseButton, BaseIcon, BasePage, BackIcon } from '@/base'
import type { DictResource } from '@/core/types/types.ts'
import { useRuntimeStore } from '@/core/stores/runtime.ts'
import Empty from '@/components/Empty.vue'
import DictList from '@/components/list/DictList.vue'
import { useRouter } from 'vue-router'
import { computed } from 'vue'
import { getDefaultDict } from '@/core/types/func.ts'
import { useFetch } from '@vueuse/core'
import { DICT_LIST } from '@/core/config/env.ts'
import { BaseInput } from '@/base'

const { nav } = useNav()
const runtimeStore = useRuntimeStore()
const router = useRouter()

function selectDict(e) {
  console.log(e.dict)
  getDictDetail(e.dict)
}

async function getDictDetail(val: DictResource) {
  runtimeStore.editDict = getDefaultDict(val)
  nav('/book/' + val.id, { from: 'list' })
}

let showSearchInput = $ref(false)
let searchKey = $ref('')
const { data: bookList, isFetching } = useFetch<DictResource[]>(resourceWrap(DICT_LIST.ARTICLE.ALL)).json()

const list = $computed(() => {
  return bookList.value?.filter(item => !item.hidden)
})

const searchList = computed<any[]>(() => {
  if (searchKey) {
    let s = searchKey.toLowerCase()
    return list.filter(item => {
      return (
        item.enName.toLowerCase().includes(s) ||
        item.name.toLowerCase().includes(s) ||
        item.category.toLowerCase().includes(s) ||
        item.tags.join('').replace('所有', '').toLowerCase().includes(s) ||
        item?.url?.toLowerCase?.().includes?.(s)
      )
    })
  }
  return []
})
</script>

<template>
  <BasePage>
    <div class="card min-h-50 book-list-page" v-loading="isFetching">
      <div class="dict-header">
        <div class="dict-header-left">
          <BackIcon @click="router.back" />
          <div class="page-title">{{ $t('book_list') }}</div>
        </div>
        <div class="dict-header-right">
          <div v-if="showSearchInput" class="search-box">
            <BaseInput
              placeholder="请输入书籍名称/缩写/类别"
              v-model="searchKey"
              class="flex-1"
              autofocus
              clearable
            />
            <BaseButton @click="((showSearchInput = false), (searchKey = ''))">{{ $t('cancel') }}</BaseButton>
          </div>
          <BaseIcon v-else :title="$t('search')" @click="showSearchInput = true">
            <IconFluentSearch24Regular />
          </BaseIcon>
        </div>
      </div>
      <div class="mt-4" v-if="searchKey">
        <DictList
          v-if="searchList.length"
          @selectDict="selectDict"
          :list="searchList"
          quantifier="篇"
          :select-id="'-1'"
        />
        <Empty v-else text="没有相关书籍" />
      </div>
      <div class="w-full mt-2" v-else>
        <DictList v-if="list?.length" @selectDict="selectDict" :list="list" quantifier="篇" :select-id="'-1'" />
      </div>
    </div>
  </BasePage>
</template>

<style scoped lang="scss">
.book-list-page {
  min-height: 60vh;
}

.dict-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  margin-bottom: 1.25rem;
}

.dict-header-left {
  display: flex;
  align-items: center;
  gap: 0.65rem;
  min-width: 0;
}

.dict-header-right {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  flex: 1;
  max-width: 32rem;
  min-width: 0;
}

.search-box {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  width: 100%;
}

@media (max-width: 768px) {
  .book-list-page {
    padding: 0.85rem;
  }

  .dict-header {
    flex-direction: column;
    align-items: stretch;
    gap: 0.75rem;
    margin-bottom: 0.9rem;
  }

  .dict-header-right {
    max-width: 100%;
  }

  .dict-header-left {
    justify-content: space-between;
    gap: 0.5rem;
  }

  .dict-header-left .page-title {
    font-size: 1.2rem;
    flex: 1;
    text-align: center;
  }

  .dict-header-right .base-icon {
    width: 2.5rem;
    height: 2.5rem;
    border-radius: 0.75rem;
    background: var(--color-third);
    border: 1px solid var(--color-line);
  }
}
</style>
