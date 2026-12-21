<template>
  <div class="base-page">
    <div class="page">
      <slot></slot>
    </div>
  </div>
</template>

<style scoped lang="scss">
.base-page {
  display: flex;
  justify-content: center;
  width: 100%;
  min-width: 0;
  box-sizing: border-box;
  padding-inline: var(--page-gutter);
}

.page {
  width: 100%;
  max-width: var(--content-max-width);
  min-width: 0;
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}
</style>
