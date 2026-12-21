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

let searchKey = $ref('')
const { data: bookList, isFetching } = useFetch<DictResource[]>(resourceWrap(DICT_LIST.ARTICLE.ALL)).json()

const list = $computed(() => {
  return bookList.value?.filter(item => !item.hidden) || []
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
          <BaseInput
            clearable
            :placeholder="$t('search') + '…'"
            :aria-label="$t('book_list') + ' · ' + $t('search')"
            v-model="searchKey"
          >
            <template #preIcon><IconFluentSearch24Regular /></template>
          </BaseInput>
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
  min-height: 60dvh;
}
.dict-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 1rem;
  margin-bottom: 1.5rem;
}
.dict-header-left {
  display: flex;
  align-items: center;
  gap: 0.6rem;
  min-width: 0;
}
.dict-header-right {
  flex: 1 1 18rem;
  min-width: 0;
  max-width: 28rem;
}
@media (max-width: 40rem) {
  .dict-header {
    align-items: stretch;
    gap: 0.75rem;
  }
  .dict-header-left,
  .dict-header-right {
    width: 100%;
    max-width: 100%;
  }
  .dict-header-left .page-title {
    font-size: 1.35rem;
  }
}
</style>
