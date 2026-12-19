<script setup lang="ts">
import type { Dict } from '@/core/types'
import { Checkbox, Progress } from '@/base'
import { withAppBaseURL } from '@/core/utils/base-url'

interface IProps {
  item?: Partial<Dict>
  quantifier?: string
  isAdd: boolean
  showCheckbox?: boolean
  checked?: boolean
  selected?: boolean
  showProgress?: boolean
  isUser?: boolean //是否是用户的词典
}

const props = withDefaults(defineProps<IProps>(), {
  showProgress: true,
  isUser: false,
})

const emit = defineEmits<{
  check: []
  click: []
}>()

const progress = $computed(() => {
  return Number(((props.item?.lastLearnIndex / props.item?.length) * 100).toFixed())
})

const studyProgress = $computed(() => {
  if (!props.showProgress) return
  return props.item?.lastLearnIndex ? props.item?.lastLearnIndex + '/' : ''
})

const SYSTEM_COVER_MAP: Record<string, string> = {
  wordCollect: '/imgs/covers/dicts/system-collect.svg',
  wordWrong: '/imgs/covers/dicts/system-wrong.svg',
  wordKnown: '/imgs/covers/dicts/system-known.svg',
  articleCollect: '/imgs/covers/dicts/system-article-collect.svg',
}

const coverSrc = $computed(() => {
  const item = props.item
  const cover =
    item?.cover ||
    (item?.id ? SYSTEM_COVER_MAP[String(item.id)] : '') ||
    (item?.custom ? '/imgs/covers/dicts/custom.svg' : '') ||
    '/imgs/covers/dicts/default.svg'
  return withAppBaseURL(cover)
})

function handleClick(e: MouseEvent) {
  if (props.showCheckbox) {
    e.stopPropagation()
    emit('check')
  } else {
    emit('click')
  }
}
</script>

<template>
  <div style="width: var(--book-width)" :id="`dict-${item?.id}`" v-if="!isAdd" @click="handleClick">
    <div
      class="book overflow-hidden relative"
      :class="[showCheckbox && 'book-selectable', (selected || checked) && 'book-selected']"
    >
      <img
        class="absolute top-0 left-0 w-full object-cover"
        :src="coverSrc"
        :alt="item?.name || ''"
        loading="lazy"
        decoding="async"
        draggable="false"
      />
      <div class="absolute bottom-2 left-3 right-3">
        <Progress
          v-if="item?.lastLearnIndex && showProgress"
          class="mt-1"
          :percentage="progress"
          :show-text="false"
        ></Progress>
      </div>
      <Checkbox
        v-if="showCheckbox"
        :model-value="checked"
        @change="$emit('check')"
        class="absolute left-2 bottom-3 z-3"
      />
    </div>
    <div class="flex justify-between items-center text-base mt-1">
      <div class="flex-1 min-w-0 truncate">{{ item?.name }}</div>
      <div class="shrink-0 ml-1 whitespace-nowrap text-sm">{{ studyProgress }}{{ item?.length }}{{ quantifier }}</div>
    </div>
  </div>
  <div v-else class="book" id="no-book" @click="handleClick">
    <div class="h-full center text-2xl">
      <IconFluentAdd16Regular />
    </div>
  </div>
</template>

<style scoped lang="scss">
.book-selectable {
  &:hover {
    border-color: var(--color-input-border);
  }
}

.book-selected {
  @apply bg-fifth;
  border-color: var(--color-select-bg) !important;
}

</style>
