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
  wordCollect: '/imgs/covers/dicts/system-collect.svg?v=2',
  wordWrong: '/imgs/covers/dicts/system-wrong.svg?v=2',
  wordKnown: '/imgs/covers/dicts/system-known.svg?v=2',
  articleCollect: '/imgs/covers/dicts/system-article-collect.svg?v=2',
}

const coverSrc = $computed(() => {
  const item = props.item
  const cover =
    item?.cover ||
    (item?.id ? SYSTEM_COVER_MAP[String(item.id)] : '') ||
    (item?.custom ? '/imgs/covers/dicts/custom.svg?v=2' : '') ||
    '/imgs/covers/dicts/default.svg?v=2'
  return withAppBaseURL(cover)
})

function handleClick(e: MouseEvent | KeyboardEvent) {
  if (props.showCheckbox) {
    e.stopPropagation()
    emit('check')
  } else {
    emit('click')
  }
}
</script>

<template>
  <div
    class="book-item"
    :id="`dict-${item?.id}`"
    v-if="!isAdd"
    role="button"
    tabindex="0"
    :aria-label="item?.name"
    @click="handleClick"
    @keydown.enter.self.prevent="handleClick"
    @keydown.space.self.prevent="handleClick"
  >
    <div class="book-card" :class="[showCheckbox && 'book-selectable', (selected || checked) && 'book-selected']">
      <img
        class="book-cover"
        width="160"
        height="224"
        :src="coverSrc"
        :alt="item?.name || ''"
        loading="lazy"
        decoding="async"
        draggable="false"
      />
      <div class="book-progress" v-if="item?.lastLearnIndex && showProgress">
        <Progress :percentage="progress" :show-text="false"></Progress>
      </div>
      <div v-if="showCheckbox" class="book-check" @click.stop="emit('check')">
        <Checkbox :model-value="checked" @onChange="$emit('check')" />
      </div>
    </div>
    <div class="book-meta">
      <div class="book-name" :title="item?.name">{{ item?.name }}</div>
      <div class="book-count">{{ studyProgress }}{{ item?.length }}{{ quantifier }}</div>
    </div>
  </div>
  <div v-else class="book-item book-add-item">
    <button class="book-card book-add" id="no-book" type="button" aria-label="Add dictionary" @click="handleClick">
      <IconFluentAdd16Regular />
    </button>
  </div>
</template>

<style scoped lang="scss">
.book-item {
  width: var(--book-width);
  min-width: 0;
  max-width: 100%;
  border-radius: 0.9rem;

  &:focus-visible {
    outline: 2px solid var(--focus-ring);
    outline-offset: 4px;
  }
  display: flex;
  flex-direction: column;
  gap: 0.45rem;
  cursor: pointer;
}

.book-card {
  position: relative;
  width: 100%;
  aspect-ratio: 5 / 7;
  border-radius: 1rem;
  overflow: hidden;
  background: var(--bg-book);
  border: 2px solid var(--book-border);
  border-bottom-width: 4px;
  transition:
    transform 0.12s ease,
    border-color 0.12s ease;
  outline: none;

  &:focus-visible {
    border-color: var(--color-accent);
  }
}

.book-item:hover .book-card,
.book-card:focus-visible {
  transform: translateY(-2px);
  border-color: var(--color-accent);
}

.book-cover {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.book-progress {
  position: absolute;
  left: 0.55rem;
  right: 0.55rem;
  bottom: 0.45rem;
  z-index: 2;
}

.book-check {
  position: absolute;
  left: 0.5rem;
  bottom: 0.5rem;
  z-index: 3;
}

.book-meta {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 0.3rem;
  min-width: 0;
  line-height: 1.25;
}

.book-name {
  min-width: 0;
  width: 100%;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-family: var(--font-display);
  font-size: 0.9rem;
  font-weight: 800;
  color: var(--color-main-text);
}

.book-count {
  flex-shrink: 0;
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--color-sub-text);
  white-space: nowrap;
}

.book-add {
  background: var(--bg-card-secend);
  border: 2px dashed var(--color-line);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--color-sub-text);
  padding: 0;
  cursor: pointer;

  svg {
    width: 1.7rem;
    height: 1.7rem;
  }

  &:hover {
    border-color: var(--color-accent);
    color: var(--color-accent-strong);
    background: var(--color-accent-soft);
  }
}

.book-selectable {
  &:hover {
    border-color: var(--color-accent);
  }
}

.book-selected {
  border-color: var(--color-accent) !important;
  box-shadow: 0 0 0 3px var(--color-accent-ring);
}

@media (max-width: 768px) {
  .book-meta {
    flex-direction: column;
    align-items: flex-start;
    gap: 0.05rem;
  }

  .book-name {
    width: 100%;
    font-size: 0.85rem;
  }

  .book-count {
    font-size: 0.8rem;
  }
}
</style>
