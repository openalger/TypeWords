<script setup lang="ts">
defineProps<{
  mainTitle?: string
  title?: string
  desc?: string
}>()
</script>

<template>
  <div class="setting-item" v-bind="$attrs">
    <div class="setting-item__main">
      <div class="setting-item__label">
        <span v-if="mainTitle" class="setting-item__main-title">{{ mainTitle }}</span>
        <span v-else-if="title" class="setting-item__title">{{ title }}</span>
      </div>
      <div class="setting-item__control">
        <slot></slot>
      </div>
    </div>
    <div v-if="desc" class="setting-item__desc">{{ desc }}</div>
  </div>
</template>

<style scoped lang="scss">
.setting-item {
  display: flex;
  flex-direction: column;
  gap: 0.45rem;
  margin: 0.9rem 0;
  padding: 0.25rem 0;
  width: 100%;
}

.setting-item__main {
  display: flex;
  align-items: center;
  gap: 1.25rem;
  width: 100%;
  min-width: 0;
  flex-wrap: wrap;
}

.setting-item__label {
  display: flex;
  flex-direction: column;
  gap: 0.2rem;
  flex: 1 1 12rem;
  min-width: 0;
  max-width: 100%;
  overflow-wrap: anywhere;
  line-height: 1.45;
  color: var(--color-main-text);
}

.setting-item__main-title {
  font-size: 1.05rem;
  font-weight: 700;
  letter-spacing: -0.01em;
}

.setting-item__title {
  font-size: 0.95rem;
  font-weight: 600;
}

.setting-item__control {
  flex: 1 1 10rem;
  min-width: 0;
  max-width: 100%;
  display: flex;
  justify-content: flex-end;
  align-items: center;
  gap: var(--space);
  flex-wrap: wrap;

  > :deep(*) {
    max-width: 100%;
    min-width: 0;
  }
}

.setting-item__desc {
  font-size: 0.85rem;
  color: var(--color-sub-text);
  line-height: 1.65;
}

@media (max-width: 1024px) {
  .setting-item__label {
    min-width: 0;
  }
}

@media (max-width: 768px) {
  .setting-item {
    margin: 0.75rem 0;
    gap: 0.4rem;
  }

  .setting-item__main {
    flex-direction: column;
    align-items: flex-start;
    gap: 0.6rem;

    > * {
      flex-basis: auto;
    }
  }

  .setting-item__label {
    min-width: auto;
    max-width: 100%;
    width: 100%;
  }

  .setting-item__control {
    width: 100%;
    justify-content: flex-start;
    gap: 0.6rem;
  }

  .setting-item__control > * {
    max-width: 100%;
  }

  .setting-item__desc {
    font-size: 0.85rem;
  }
}

@media (max-width: 480px) {
  .setting-item__main-title,
  .setting-item__title {
    font-size: 1rem;
  }

  .setting-item__desc {
    font-size: 0.8rem;
  }
}
</style>
