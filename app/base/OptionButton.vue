<script setup lang="ts">
let open = $ref(false)
</script>

<template>
  <div class="flex box-border cp option-button">
    <div class="option-wrap" @click="open = false">
      <slot></slot>
    </div>
    <div class="relative">
      <div
        class="more w-11 rounded-r-xl h-full center box-border transition-all duration-200"
        role="button"
        tabindex="0"
        :aria-expanded="open"
        @click.stop="open = !open"
        @keydown.enter.prevent="open = !open"
      >
        <IconFluentChevronDown20Regular class="chevron" :class="{ 'rotate-180': open }" />
      </div>
      <div v-if="open" class="fixed inset-0 z-1" @click="open = false"></div>
      <div
        class="options space-y-2 btn-no-margin pt-2 absolute z-2 right-0 min-w-36"
        :class="
          open
            ? 'opacity-100 scale-100 pointer-events-auto'
            : 'opacity-0 scale-95 pointer-events-none group-hover:opacity-100 group-hover:scale-100 group-hover:pointer-events-auto'
        "
        @click="open = false"
      >
        <div class="options-inner flex flex-col gap-2">
          <slot name="options"></slot>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped lang="scss">
.option-button {
  min-width: 0;

  &.is-disabled {
    .more {
      background: var(--btn-primary-disabled);
      color: var(--color-sub-text);
      border-bottom-color: var(--color-line);
      border-left-color: transparent;
      pointer-events: none;
    }
  }
}

.option-wrap {
  width: 100%;
  display: flex;
  min-width: 0;
  :deep(.base-button) {
    width: 100%;
    border-top-right-radius: 0 !important;
    border-bottom-right-radius: 0 !important;
  }
}

.more {
  color: #163500;
  border: 2px solid transparent;
  border-bottom-width: 4px;
  .chevron {
    transition: transform 0.2s ease;
    width: 1.1rem;
    height: 1.1rem;
  }
}

.options {
  top: calc(100% + 0.45rem);
  right: 0;
  z-index: 40;
  min-width: 10.5rem;
  max-width: calc(100vw - 2rem);
  transition:
    opacity 0.15s ease,
    transform 0.15s ease;

  .options-inner {
    padding: 0.45rem;
    border-radius: 1rem;
    background: var(--color-card-bg);
    border: 2px solid var(--color-line);
    border-bottom-width: 4px;
    box-shadow: var(--shadow-pop);
  }

  :deep(.base-button) {
    margin-left: 0 !important;
    width: 100%;
  }
}

@media (max-width: 768px) {
  .options {
    top: auto;
    bottom: calc(100% + 0.45rem);
  }
}

.primary-btn {
  .more {
    background: var(--btn-primary);
    color: #163500;
    border-bottom-color: var(--btn-primary-shadow);
    border-left-color: var(--btn-primary-shadow);
    &:hover {
      background: var(--btn-primary-hover);
    }
  }
}

.orange-btn {
  .more {
    background: var(--btn-orange);
    color: #3d2c00;
    border-bottom-color: var(--btn-orange-shadow);
    border-left-color: var(--btn-orange-shadow);
    &:hover {
      background: var(--btn-orange-hover);
    }
  }
}
</style>
