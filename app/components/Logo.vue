<script setup lang="ts">
import { useSettingStore } from '@/core/stores/setting.ts'
import { useRouter } from 'vue-router'
import { withAppBaseURL } from '@/core/utils/base-url'

const settingStore = useSettingStore()
const router = useRouter()
const darkLogoSrc = withAppBaseURL('/imgs/logo/logo-text-black.png')
const lightLogoSrc = withAppBaseURL('/imgs/logo/logo-text-white.png')

function goHome() {
  router.push('/')
}
</script>

<template>
  <div class="center logo" @click="goHome" role="link" tabindex="0" aria-label="TypeWords home" @keydown.enter="goHome">
    <img v-show="settingStore.theme === 'dark'" :src="lightLogoSrc" alt="TypeWords" />
    <img v-show="settingStore.theme !== 'dark'" :src="darkLogoSrc" alt="TypeWords" />
  </div>
</template>

<style scoped lang="scss">
.logo {
  cursor: pointer;
}

img {
  cursor: pointer;
  height: 2rem;
  width: auto;
}
</style>
