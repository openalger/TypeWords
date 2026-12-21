<script setup lang="ts">
import BaseIcon from '../BaseIcon.vue'
import { useAttrs } from 'vue'
import { useRouter } from 'vue-router'

defineOptions({ inheritAttrs: false })
const attrs = useAttrs()
const router = useRouter()

function onClick() {
  if (!attrs.onClick) {
    router.back()
  }
}
</script>

<template>
  <BaseIcon v-bind="attrs" :title="$t('back')" @click="onClick">
    <IconFluentChevronLeft28Filled />
  </BaseIcon>
</template>

<style scoped lang="scss"></style>
