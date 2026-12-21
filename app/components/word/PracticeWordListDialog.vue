<script setup lang="ts">
import BaseTable from '@/components/BaseTable.vue'
import WordItem from './WordItem.vue'
import { defineAsyncComponent } from 'vue'
import type { TaskWords } from '@/core'
import { Checkbox } from '@/base'

const Dialog = defineAsyncComponent(() => import('@/base/dialog/Dialog.vue'))

const model = defineModel()
defineProps<{
  data: TaskWords
}>()

let showTranslate = $ref(false)
</script>

<template>
  <Dialog v-model="model" padding title="任务">
    <div class="practice-lists">
      <div class="practice-list">
        <div class="flex justify-between items-center">
          <span class="title">新词 {{ data.new.length }} 个</span>
          <Checkbox v-model="showTranslate">翻译</Checkbox>
        </div>
        <BaseTable
          class="overflow-auto flex-1 min-w-0 min-h-0"
          :list="data.new"
          :loading="false"
          :show-toolbar="false"
          :showPagination="false"
        >
          <template v-slot="item">
            <WordItem :item="item.item" :show-translate="showTranslate" :index="item.index" :show-option="false" />
          </template>
        </BaseTable>
      </div>
      <div class="practice-list" v-if="data.review.length">
        <div class="flex justify-between items-center">
          <span class="title">{{ $t('review') }}{{ data.review.length }} 个</span>
        </div>
        <BaseTable
          class="overflow-auto flex-1 min-w-0 min-h-0"
          :list="data.review"
          :loading="false"
          :show-toolbar="false"
          :showPagination="false"
        >
          <template v-slot="item">
            <WordItem :item="item.item" :show-translate="showTranslate" :index="item.index" :show-option="false" />
          </template>
        </BaseTable>
      </div>
    </div>
  </Dialog>
</template>

<style scoped lang="scss">
.practice-lists {
  display: flex;
  gap: 1rem;
  width: 48rem;
  max-width: 100%;
  height: min(70dvh, 42rem);
  min-height: 0;
  padding-bottom: 1rem;
}
.practice-list {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  flex: 1;
  min-width: 0;
  min-height: 0;
}
@media (max-width: 40rem) {
  .practice-lists {
    flex-direction: column;
    height: auto;
  }
  .practice-list {
    min-height: 12rem;
    max-height: 32rem;
  }
}
</style>
