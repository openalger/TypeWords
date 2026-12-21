<script setup lang="ts">
import { BaseIcon, ToastComponent } from '@/base'
import Logo from '@/components/Logo.vue'
import IeDialog from '@/components/dialog/IeDialog.vue'
import useTheme from '@/core/hooks/theme.ts'
import { useRuntimeStore } from '@/core/stores/runtime.ts'
import { useSettingStore } from '@/core/stores/setting.ts'
import { ShortcutKey } from '@/core/types/enum.ts'
import { onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import 'vue-virtual-scroller/dist/vue-virtual-scroller.css'
import { useInit } from '@/core/composables/useInit.ts'
import { useI18n } from 'vue-i18n'
import { Cloud, cloudState, hydrateCloudState } from '@/core/utils/cloud'
import WordCollectPopover from '@/components/word/WordCollectPopover.vue'

const router = useRouter()
const route = useRoute()
const { toggleTheme, getTheme, setTheme } = useTheme()
const runtimeStore = useRuntimeStore()
const settingStore = useSettingStore()
let expand = $ref(false)
let langOpen = $ref(false)
const init = useInit()

function toggleExpand(n: boolean) {
  expand = n
  document.documentElement.style.setProperty('--aside-width', n ? '15rem' : '4.75rem')
}

watch(
  () => settingStore.load,
  n => {
    if (!n) return
    toggleExpand(settingStore.sideExpand)
    setTheme(settingStore.theme)
  }
)

watch(
  () => settingStore.theme,
  n => {
    setTheme(n)
  }
)

const { locales, setLocale, locale } = useI18n()

const isPracticeRoute = $computed(() => {
  return ['/practice-words', '/words-test', '/practice-articles'].some(p => route.path.startsWith(p))
})

const isWordsRoute = $computed(() => {
  return (
    route.path === '/' ||
    route.path === '/words' ||
    route.path.startsWith('/practice-words') ||
    route.path.startsWith('/words-test')
  )
})

const isDictRoute = $computed(() => route.path.startsWith('/dict'))

const isArticlesRoute = $computed(() => {
  return (
    route.path.startsWith('/articles') || route.path.startsWith('/book') || route.path.startsWith('/practice-articles')
  )
})

const showIcon = $computed(() => {
  return ['/', '/words', '/articles', '/setting', '/help', '/doc', '/feedback', '/login'].includes(route.path)
})

const userInitial = $computed(() => (cloudState.user?.username || '?').slice(0, 1).toUpperCase())

function selectLocale(code: string) {
  setLocale(code)
  langOpen = false
}

onMounted(() => {
  hydrateCloudState()
  init()
  window.umami?.track('sync', { check: Cloud.check() })
})

watch(() => settingStore.sideExpand, toggleExpand)
watch(
  () => route.fullPath,
  () => {
    langOpen = false
  }
)

function onMouseEnter() {
  if (!settingStore.sideExpand) expand = true
}

function onMouseLeave() {
  if (!settingStore.sideExpand) expand = false
}
</script>

<template>
  <div class="layout anim" @keydown.esc="langOpen = false">
    <a class="skip-link" href="#main-content">{{ $t('skip_to_content') }}</a>
    <div class="aside space" aria-hidden="true"></div>
    <aside class="aside fixed" :class="!expand && 'hidden-span'" @mouseenter="onMouseEnter" @mouseleave="onMouseLeave">
      <div class="aside-top">
        <div v-if="expand" class="brand-row">
          <Logo />
          <button
            class="pin-btn"
            :aria-label="settingStore.sideExpand ? 'Collapse sidebar' : 'Expand sidebar'"
            @click="settingStore.sideExpand = !settingStore.sideExpand"
          >
            <IconFluentPin24Filled v-if="settingStore.sideExpand" class="-rotate-45" />
            <IconFluentPin20Regular v-else class="-rotate-45" />
          </button>
        </div>
        <div v-else class="brand-mark">TW</div>

        <nav class="nav-group">
          <NuxtLink to="/" class="nav-row" :aria-label="$t('words')" :class="{ active: isWordsRoute }">
            <span class="nav-icon"><IconFluentTextUnderlineDouble20Regular /></span>
            <span class="nav-label">{{ $t('words') }}</span>
          </NuxtLink>
          <NuxtLink to="/dict-list" class="nav-row" :aria-label="$t('dict_list')" :class="{ active: isDictRoute }">
            <span class="nav-icon"><IconFluentBookNumber20Filled /></span>
            <span class="nav-label">{{ $t('dictionary_nav') }}</span>
          </NuxtLink>
          <NuxtLink to="/articles" class="nav-row" :aria-label="$t('articles')" :class="{ active: isArticlesRoute }">
            <span class="nav-icon"><IconFluentBookLetter20Regular /></span>
            <span class="nav-label">{{ $t('articles') }}</span>
          </NuxtLink>
          <NuxtLink
            to="/feedback"
            class="nav-row"
            :aria-label="$t('feedback')"
            :class="{ active: route.path === '/feedback' }"
          >
            <span class="nav-icon"><IconFluentCommentEdit20Regular /></span>
            <span class="nav-label">{{ $t('feedback') }}</span>
          </NuxtLink>
          <NuxtLink to="/doc" class="nav-row" :aria-label="$t('document')" :class="{ active: route.path === '/doc' }">
            <span class="nav-icon"><IconFluentDocument20Regular /></span>
            <span class="nav-label">{{ $t('document') }}</span>
          </NuxtLink>
          <NuxtLink to="/help" class="nav-row" :aria-label="$t('help')" :class="{ active: route.path === '/help' }">
            <span class="nav-icon"><IconFluentQuestionCircle20Regular /></span>
            <span class="nav-label">{{ $t('help') }}</span>
          </NuxtLink>
        </nav>
      </div>

      <div class="aside-bottom">
        <NuxtLink
          :to="cloudState.user ? '/setting?index=6' : '/login'"
          class="account-card"
          :aria-label="cloudState.user ? cloudState.user.username : $t('login_register')"
          :class="{ guest: !cloudState.user }"
        >
          <span class="avatar">{{ cloudState.user ? userInitial : '?' }}</span>
          <span class="account-text">
            <span class="account-name">{{ cloudState.user ? cloudState.user.username : $t('login_register') }}</span>
            <span class="account-sub">{{ cloudState.user ? $t('account_sync') : $t('account_page_desc') }}</span>
          </span>
        </NuxtLink>
        <NuxtLink
          to="/setting"
          class="nav-row"
          :aria-label="$t('setting')"
          :class="{ active: route.path === '/setting' }"
        >
          <span class="nav-icon"><IconFluentSettings20Regular /></span>
          <span class="nav-label">{{ $t('setting') }}</span>
          <span class="red-point" v-if="runtimeStore.isError"></span>
        </NuxtLink>
      </div>
    </aside>

    <!-- 移动端顶部栏 -->
    <header v-if="!isPracticeRoute" class="mobile-header">
      <Logo class="mobile-logo" />
      <div class="mobile-header-actions">
        <NuxtLink
          :to="cloudState.user ? '/setting?index=6' : '/login'"
          class="mobile-account"
          :class="{ guest: !cloudState.user }"
        >
          <IconFluentPerson20Regular />
          <span class="truncate">{{ cloudState.user ? cloudState.user.username : $t('login') }}</span>
        </NuxtLink>
        <div class="relative">
          <button
            type="button"
            class="mobile-icon-btn"
            :aria-label="$t('language')"
            :aria-expanded="langOpen"
            @click="langOpen = !langOpen"
          >
            <IconPhTranslate />
          </button>
          <div v-if="langOpen" class="fixed inset-0 z-40" @click="langOpen = false"></div>
          <div v-if="langOpen" class="mobile-lang-menu">
            <button
              v-for="item in locales"
              :key="item.code"
              :class="{ active: item.code === locale }"
              @click="selectLocale(item.code)"
            >
              {{ item.name }}
            </button>
          </div>
        </div>
        <button class="mobile-icon-btn" :aria-label="$t('toggle_theme')" @click="toggleTheme">
          <IconFluentWeatherMoon16Regular v-if="getTheme() === 'light'" />
          <IconFluentWeatherSunny16Regular v-else />
        </button>
      </div>
    </header>

    <!-- 移动端底部导航 -->
    <nav v-if="!isPracticeRoute" class="mobile-bottom-nav" aria-label="Main navigation">
      <NuxtLink to="/" class="mobile-tab" :class="{ active: isWordsRoute }">
        <IconFluentTextUnderlineDouble20Regular />
        <span>{{ $t('words') }}</span>
      </NuxtLink>
      <NuxtLink to="/dict-list" class="mobile-tab" :class="{ active: isDictRoute }">
        <IconFluentBookNumber20Filled />
        <span>{{ $t('dictionary_nav') }}</span>
      </NuxtLink>
      <NuxtLink to="/articles" class="mobile-tab" :class="{ active: isArticlesRoute }">
        <IconFluentBookLetter20Regular />
        <span>{{ $t('articles') }}</span>
      </NuxtLink>
      <NuxtLink to="/setting" class="mobile-tab" :class="{ active: route.path === '/setting' }">
        <IconFluentSettings20Regular />
        <span>{{ $t('setting') }}</span>
        <span class="red-point" v-if="runtimeStore.isError"></span>
      </NuxtLink>
    </nav>

    <IeDialog />

    <main id="main-content" tabindex="-1" class="main-content" :class="{ 'is-practice': isPracticeRoute }">
      <NuxtLink to="/setting?index=6" class="sync-toast" v-if="runtimeStore.isError">
        <ToastComponent
          type="error"
          :duration="0"
          :shadow="false"
          :showClose="false"
          :message="$t('sync_failed_toast')"
        />
      </NuxtLink>
      <router-view></router-view>

      <div class="top-actions" v-if="showIcon && !isPracticeRoute">
        <div class="relative">
          <BaseIcon :title="$t('language')" @click="langOpen = !langOpen">
            <IconPhTranslate />
          </BaseIcon>
          <div v-if="langOpen" class="fixed inset-0 z-40" @click="langOpen = false"></div>
          <div v-if="langOpen" class="lang-menu">
            <button
              v-for="item in locales"
              :key="item.code"
              :class="{ active: item.code === locale }"
              @click="selectLocale(item.code)"
            >
              {{ item.name }}
            </button>
          </div>
        </div>

        <BaseIcon
          :title="`${$t('toggle_theme')}(${settingStore.shortcutKeyMap[ShortcutKey.ToggleTheme]})`"
          @click="toggleTheme"
        >
          <IconFluentWeatherMoon16Regular v-if="getTheme() === 'light'" />
          <IconFluentWeatherSunny16Regular v-else />
        </BaseIcon>
      </div>
    </main>
    <WordCollectPopover />
  </div>
</template>

<style scoped lang="scss">
.layout {
  display: flex;
  width: 100%;
  min-height: 100dvh;
  background: var(--color-primary);
}

.skip-link {
  position: fixed;
  top: 0.75rem;
  left: 1rem;
  z-index: var(--z-toast);
  transform: translateY(-180%);
  padding: 0.65rem 1rem;
  border-radius: var(--radius-control);
  background: var(--color-card-bg);
  color: var(--color-main-text);

  &:focus-visible {
    transform: none;
  }
}

.aside {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  width: var(--aside-width);
  height: 100dvh;
  box-sizing: border-box;
  background: var(--color-second);
  border-right: 1px solid var(--color-line);
  z-index: 100;

  &.space {
    flex-shrink: 0;
    border: none;
    background: transparent;
  }
  &.fixed {
    position: fixed;
    inset: 0 auto 0 0;
    width: 15rem;
  }
  &.hidden-span {
    width: 4.75rem;
  }
}

.aside-top {
  display: flex;
  flex-direction: column;
  flex: 1;
  min-height: 0;
  gap: 0.5rem;
  padding: 1rem 0.65rem;
  overflow-y: auto;
  overflow-x: clip;
}

.brand-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
  min-height: 2.75rem;
  margin-bottom: 0.5rem;

  :deep(img) {
    max-width: 9rem;
    height: auto;
  }
}

.brand-mark {
  display: grid;
  place-items: center;
  width: 2.75rem;
  height: 2.75rem;
  flex-shrink: 0;
  margin: 0 auto 1rem;
  border-radius: var(--radius-control);
  background: var(--color-accent);
  color: var(--color-accent-ink);
  font-family: var(--font-display);
  font-size: 0.9rem;
  font-weight: 800;
}

.pin-btn {
  display: grid;
  place-items: center;
  width: 2.75rem;
  height: 2.75rem;
  flex-shrink: 0;
  padding: 0;
  border: 1px solid var(--color-line);
  border-radius: var(--radius-control);
  background: var(--color-card-bg);
  color: var(--color-sub-text);
  cursor: pointer;

  &:hover {
    background: var(--color-third);
    color: var(--color-main-text);
  }
  svg {
    width: 1.1rem;
    height: 1.1rem;
  }
}

.nav-group {
  display: flex;
  flex-direction: column;
  gap: 0.3rem;
}

.nav-row {
  position: relative;
  display: flex;
  align-items: center;
  gap: 0.7rem;
  min-height: 3rem;
  padding: 0.4rem 0.6rem;
  box-sizing: border-box;
  border-radius: var(--radius-control);
  color: var(--color-sub-text);
  text-decoration: none;
  font-family: var(--font-display);
  font-size: 0.9rem;
  font-weight: 700;
  white-space: nowrap;
  transition:
    background-color 150ms ease-out,
    color 150ms ease-out;

  &:hover {
    background: var(--color-third);
    color: var(--color-main-text);
  }
  &.active {
    background: var(--color-accent-soft);
    color: var(--color-accent-strong);
  }
  .nav-icon {
    display: grid;
    place-items: center;
    width: 2rem;
    height: 2rem;
    flex-shrink: 0;
  }
  .nav-icon svg {
    width: 1.3rem;
    height: 1.3rem;
  }
  .nav-label {
    min-width: 0;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .red-point {
    width: 0.4rem;
    height: 0.4rem;
    right: 0.5rem;
    top: 0.5rem;
  }
}

.aside-bottom {
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
  gap: 0.4rem;
  padding: 0.75rem 0.65rem;
  border-top: 1px solid var(--color-line);
}

.account-card {
  display: flex;
  align-items: center;
  gap: 0.65rem;
  min-height: 3.75rem;
  padding: 0.6rem;
  box-sizing: border-box;
  border: 1px solid var(--color-line);
  border-radius: var(--radius-control);
  text-decoration: none;
  color: var(--color-main-text);
  background: var(--color-card-bg);

  &:hover {
    border-color: var(--color-accent-strong);
  }
  &.guest {
    background: var(--color-accent-soft);
  }
  .avatar {
    display: grid;
    place-items: center;
    width: 2.25rem;
    height: 2.25rem;
    flex-shrink: 0;
    border-radius: 50%;
    background: var(--color-accent);
    color: var(--color-accent-ink);
    font-weight: 800;
  }
  .account-text {
    display: flex;
    flex-direction: column;
    min-width: 0;
    gap: 0.15rem;
  }
  .account-name {
    font-size: 0.85rem;
    font-weight: 700;
  }
  .account-sub {
    font-size: 0.75rem;
    color: var(--color-sub-text);
  }
  .account-name,
  .account-sub {
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
}

.aside.hidden-span {
  .nav-label,
  .account-text {
    display: none;
  }
  .nav-row {
    justify-content: center;
    padding-inline: 0;
  }
  .account-card {
    justify-content: center;
    padding-inline: 0;
  }
}

.main-content {
  position: relative;
  flex: 1;
  min-width: 0;
  min-height: 100dvh;
  box-sizing: border-box;
  padding-top: var(--app-header-height);
  padding-bottom: 1rem;

  &.is-practice {
    padding: 0;
  }
}

.top-actions {
  position: fixed;
  top: 0.65rem;
  right: var(--page-gutter);
  z-index: 80;
  display: flex;
  align-items: center;
  gap: 0.2rem;
  padding: 0.2rem;
  border: 1px solid var(--color-line);
  border-radius: 0.9rem;
  background: var(--color-card-bg);
}

.lang-menu,
.mobile-lang-menu {
  position: absolute;
  right: 0;
  top: calc(100% + 0.5rem);
  z-index: 90;
  display: flex;
  flex-direction: column;
  gap: 0.15rem;
  width: 11rem;
  max-height: min(60dvh, 26rem);
  padding: 0.4rem;
  box-sizing: border-box;
  overflow-y: auto;
  overscroll-behavior: contain;
  border: 1px solid var(--color-line);
  border-radius: 0.9rem;
  background: var(--color-card-bg);
  box-shadow: var(--shadow-pop);

  button {
    min-height: 2.75rem;
    padding: 0.5rem 0.7rem;
    border: none;
    border-radius: 0.6rem;
    background: transparent;
    color: var(--color-main-text);
    text-align: left;
    font-size: 0.9rem;
    cursor: pointer;
    white-space: nowrap;
  }
  button:hover,
  button.active {
    background: var(--color-accent-soft);
    color: var(--color-accent-strong);
  }
}

.sync-toast {
  display: flex;
  justify-content: center;
  width: fit-content;
  max-width: calc(100% - 2 * var(--page-gutter));
  margin: 0 auto 1rem;
  text-decoration: none;
}

.mobile-header,
.mobile-bottom-nav {
  display: none;
}

@media (max-width: 64rem) {
  .layout {
    display: block;
  }
  .aside {
    display: none;
  }

  .mobile-header {
    position: fixed;
    inset: 0 0 auto;
    z-index: var(--z-sticky);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.5rem;
    height: var(--app-header-height);
    padding: env(safe-area-inset-top, 0px) max(0.75rem, env(safe-area-inset-right, 0px)) 0
      max(0.75rem, env(safe-area-inset-left, 0px));
    box-sizing: border-box;
    border-bottom: 1px solid var(--color-line);
    background: var(--color-second);
  }

  .mobile-logo {
    width: clamp(5.5rem, 25vw, 8.75rem);
    min-width: 0;
    flex-shrink: 1;

    :deep(img) {
      width: 100%;
      height: auto;
      max-width: 100%;
    }
  }

  .mobile-header-actions {
    display: flex;
    align-items: center;
    gap: 0.3rem;
    min-width: 0;
  }
  .mobile-account {
    display: inline-flex;
    align-items: center;
    gap: 0.3rem;
    min-width: 0;
    max-width: 8rem;
    min-height: 2.75rem;
    padding: 0 0.55rem;
    box-sizing: border-box;
    border: 1px solid var(--color-line);
    border-radius: var(--radius-control);
    background: var(--color-third);
    color: var(--color-main-text);
    font-size: 0.85rem;
    font-weight: 700;
  }
  .mobile-account.guest {
    background: var(--color-accent);
    color: var(--color-accent-ink);
    border-color: var(--color-accent-2);
  }
  .mobile-account svg {
    width: 1rem;
    height: 1rem;
    flex-shrink: 0;
  }
  .mobile-account span {
    min-width: 0;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .mobile-icon-btn {
    display: grid;
    place-items: center;
    width: 2.75rem;
    height: 2.75rem;
    padding: 0;
    flex-shrink: 0;
    border: 1px solid var(--color-line);
    border-radius: var(--radius-control);
    background: var(--color-card-bg);
    color: var(--color-main-text);
    cursor: pointer;
  }
  .mobile-icon-btn svg {
    width: 1.2rem;
    height: 1.2rem;
  }
  .mobile-icon-btn:active {
    background: var(--color-third);
  }

  .mobile-bottom-nav {
    position: fixed;
    inset: auto 0 0;
    z-index: var(--z-sticky);
    display: flex;
    align-items: stretch;
    gap: 0.25rem;
    height: var(--app-nav-height);
    padding: 0.4rem max(0.5rem, env(safe-area-inset-right, 0px)) calc(0.4rem + env(safe-area-inset-bottom, 0px))
      max(0.5rem, env(safe-area-inset-left, 0px));
    box-sizing: border-box;
    border-top: 1px solid var(--color-line);
    background: var(--color-second);
  }

  .mobile-tab {
    position: relative;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    flex: 1;
    min-width: 0;
    gap: 0.2rem;
    padding: 0.25rem 0;
    border-radius: var(--radius-control);
    color: var(--color-sub-text);
    text-decoration: none;
    font-size: clamp(0.65rem, 2.7vw, 0.75rem);
    font-weight: 700;
  }
  .mobile-tab svg {
    width: 1.3rem;
    height: 1.3rem;
  }
  .mobile-tab span {
    max-width: 100%;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .mobile-tab.active {
    color: var(--color-accent-strong);
    background: var(--color-accent-soft);
  }
  .mobile-tab .red-point {
    width: 0.4rem;
    height: 0.4rem;
    top: 0.2rem;
    right: calc(50% - 1rem);
  }

  .main-content {
    padding-top: calc(var(--app-header-height) + 0.85rem);
    padding-bottom: calc(var(--app-nav-height) + 1rem);
  }
  .main-content.is-practice {
    padding: 0;
  }
  .top-actions {
    display: none;
  }
}
</style>
