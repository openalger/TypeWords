<script setup lang="ts">
defineProps<{ q: string; a?: string | string[] }>()
</script>

<template>
  <details class="qa-item">
    <summary>
      <span>{{ q }}</span>
      <IconFluentChevronDown20Regular aria-hidden="true" />
    </summary>
    <div class="content">
      <template v-if="Array.isArray(a)"
        ><p v-for="(answer, index) in a" :key="index">
          {{ a.length > 1 ? `${index + 1}. ` : '' }}{{ answer }}
        </p></template
      >
      <p v-else-if="a">{{ a }}</p>
      <slot></slot>
    </div>
  </details>
</template>

<style scoped lang="scss">
.qa-item {
  margin: 0;
  min-width: 0;
}
summary {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  padding-block: 1rem;
  min-height: 44px;
  cursor: pointer;
  list-style: none;
  font-size: 1rem;
  font-weight: 600;
}
summary::-webkit-details-marker {
  display: none;
}
summary span {
  min-width: 0;
  overflow-wrap: anywhere;
}
summary svg {
  width: 1.2rem;
  height: 1.2rem;
  flex-shrink: 0;
}
details[open] summary svg {
  transform: rotate(180deg);
}
.content {
  padding-bottom: 1rem;
  color: var(--color-sub-text);
  font-size: 1rem;
  line-height: 1.7;
  overflow-wrap: anywhere;
}
.content p {
  margin: 0 0 0.65rem;
}
summary:focus-visible {
  outline: 2px solid var(--focus-ring);
  outline-offset: 3px;
  border-radius: var(--radius-control);
}
</style>
