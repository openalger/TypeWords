<script setup lang="ts">
import { BaseButton } from '@/base'
import type { Resource } from '@/core/types'

defineProps<{ resource: Resource }>()
const emit = defineEmits(['openLink'])
</script>

<template>
  <div class="card-white resource-card">
    <div v-if="resource.type !== 'list'" class="resource-body">
      <h3 class="resource-title">{{ resource.name }}</h3>
      <p v-if="resource.author" class="resource-meta">
        <strong>{{ $t('author') }}</strong
        >{{ resource.author }}
      </p>
      <p v-if="resource.features" class="resource-meta">
        <strong>{{ $t('features') }}</strong
        >{{ resource.features }}
      </p>
      <p v-if="resource.suitable" class="resource-meta">
        <strong>{{ $t('suitable_for') }}</strong
        >{{ resource.suitable }}
      </p>
      <p v-if="resource.description" class="resource-meta">{{ resource.description }}</p>
      <span v-if="resource.difficulty" class="difficulty">{{ resource.difficulty }}</span>
    </div>
    <div v-else class="resource-body">
      <div v-for="item in resource.children" :key="item.name" class="resource-entry">
        <h3 class="resource-title">{{ item.name }}</h3>
        <p v-if="item.author" class="resource-meta">
          <strong>{{ $t('author') }}</strong
          >{{ item.author }}
        </p>
        <p v-if="item.features" class="resource-meta">
          <strong>{{ $t('features') }}</strong
          >{{ item.features }}
        </p>
        <p v-if="item.suitable" class="resource-meta">
          <strong>{{ $t('suitable_for') }}</strong
          >{{ item.suitable }}
        </p>
        <p v-if="item.description" class="resource-meta">{{ item.description }}</p>
        <span v-if="item.difficulty" class="difficulty">{{ item.difficulty }}</span>
      </div>
    </div>
    <BaseButton v-if="resource.link" type="info" class="resource-open" @click="emit('openLink', resource.link)">{{
      $t('open_link')
    }}</BaseButton>
  </div>
</template>

<style scoped lang="scss">
.resource-card {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 1rem;
  margin-bottom: 0;
  min-width: 0;
}
.resource-title {
  margin: 0 0 0.75rem;
  font-size: 1.1rem;
  font-weight: 700;
  line-height: 1.4;
}
.resource-meta {
  margin: 0 0 0.6rem;
  color: var(--color-sub-text);
  font-size: 0.9rem;
  line-height: 1.6;
  overflow-wrap: anywhere;
}
.resource-meta strong {
  color: var(--color-main-text);
  font-weight: 600;
}
.difficulty {
  display: inline-flex;
  padding: 0.2rem 0.6rem;
  border-radius: 0.5rem;
  background: var(--color-third);
  color: var(--color-sub-text);
  font-size: 0.8rem;
}
.resource-entry + .resource-entry {
  padding-top: 1rem;
  margin-top: 1rem;
  border-top: 1px solid var(--color-line);
}
.resource-open {
  align-self: flex-start;
}
@media (max-width: 40rem) {
  .resource-open {
    width: 100%;
  }
}
</style>
