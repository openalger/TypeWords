<script setup lang="ts">

</script>

<template>
  <div class="flex justify-center">
    <div class="page 3xl:w-[50vw] 2xl:w-[60vw] xl:w-[70vw] lg:w-[75vw]">
      <slot></slot>
    </div>
  </div>
</template>

<style scoped lang="scss">
.page {
  min-height: calc(100vh - 4rem);
  margin-top: 0;
  min-width: 0;
}

@media (max-width: 768px) {
  .page {
    width: 100% !important;
    max-width: 100%;
    margin-top: 0;
    min-height: 0;
    padding: 0 0.75rem;
    box-sizing: border-box;
  }
}

@media (max-width: 480px) {
  .page {
    padding: 0 0.6rem;
  }
}
</style>
