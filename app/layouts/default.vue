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
import MiniProgram from '@/components/MiniProgram.vue'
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
  return route.path.startsWith('/articles') || route.path.startsWith('/book') || route.path.startsWith('/practice-articles')
})

const isWordsSection = $computed(() => isWordsRoute || isDictRoute)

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

function onMouseEnter() {
  !settingStore.sideExpand && toggleExpand(true)
}

function onMouseLeave() {
  !settingStore.sideExpand && toggleExpand(false)
}
</script>

<template>
  <div class="layout anim">
    <div class="aside space"></div>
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
          <NuxtLink to="/" class="nav-row" :class="{ active: isWordsSection }">
            <span class="nav-icon"><IconFluentTextUnderlineDouble20Regular /></span>
            <span class="nav-label">{{ $t('words') }}</span>
          </NuxtLink>
          <NuxtLink to="/articles" class="nav-row" :class="{ active: isArticlesRoute }">
            <span class="nav-icon"><IconFluentBookLetter20Regular /></span>
            <span class="nav-label">{{ $t('articles') }}</span>
          </NuxtLink>
          <NuxtLink to="/feedback" class="nav-row" :class="{ active: route.path === '/feedback' }">
            <span class="nav-icon"><IconFluentCommentEdit20Regular /></span>
            <span class="nav-label">{{ $t('feedback') }}</span>
          </NuxtLink>
          <NuxtLink to="/doc" class="nav-row" :class="{ active: route.path === '/doc' }">
            <span class="nav-icon"><IconFluentDocument20Regular /></span>
            <span class="nav-label">{{ $t('document') }}</span>
          </NuxtLink>
          <NuxtLink to="/help" class="nav-row" :class="{ active: route.path === '/help' }">
            <span class="nav-icon"><IconFluentQuestionCircle20Regular /></span>
            <span class="nav-label">{{ $t('help') }}</span>
          </NuxtLink>
        </nav>
      </div>

      <div class="aside-bottom">
        <NuxtLink
          :to="cloudState.user ? '/setting?index=6' : '/login'"
          class="account-card"
          :class="{ guest: !cloudState.user }"
        >
          <span class="avatar">{{ cloudState.user ? userInitial : '?' }}</span>
          <span class="account-text">
            <span class="account-name">{{ cloudState.user ? cloudState.user.username : $t('login_register') }}</span>
            <span class="account-sub">{{ cloudState.user ? $t('account_sync') : $t('account_page_desc') }}</span>
          </span>
        </NuxtLink>
        <NuxtLink to="/setting" class="nav-row" :class="{ active: route.path === '/setting' }">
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
          <button class="mobile-icon-btn" aria-label="Language" @click="langOpen = !langOpen">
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
        <span>{{ $t('dict_list') }}</span>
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

    <div class="main-content" :class="{ 'is-practice': isPracticeRoute }">
      <div class="sync-toast" v-if="runtimeStore.isError" @click="router.push('/setting?index=6')">
        <ToastComponent
          type="error"
          :duration="0"
          :shadow="false"
          :showClose="false"
          :message="$t('sync_failed_toast')"
        />
      </div>
      <router-view></router-view>

      <div class="top-actions" v-if="showIcon && !isPracticeRoute">
        <MiniProgram v-if="settingStore.load && !settingStore.first" />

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
    </div>
    <WordCollectPopover />
  </div>
</template>

<style scoped lang="scss">
.layout {
  width: 100%;
  height: 100%;
  display: flex;
  background: var(--color-primary);
  min-height: 100vh;
}

.aside {
  background: var(--color-second);
  height: 100vh;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  width: var(--aside-width);
  transition: width 0.25s ease;
  z-index: 100;
  overflow: hidden;
  border-right: 2px solid var(--color-line);

  &.space {
    flex-shrink: 0;
    border-right: none;
    background: transparent;
  }

  &.fixed {
    position: fixed;
    top: 0;
    left: 0;
    bottom: 0;
  }
}

.aside-top {
  padding: 1rem 0.75rem;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.brand-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
  padding: 0.15rem 0.25rem 0.5rem;
  min-height: 2.75rem;
}

.brand-mark {
  width: 2.75rem;
  height: 2.75rem;
  border-radius: 0.9rem;
  background: var(--color-accent);
  color: #163500;
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: var(--font-display);
  font-weight: 800;
  font-size: 0.9rem;
  letter-spacing: -0.03em;
  margin: 0 auto 0.5rem;
  border-bottom: 4px solid var(--color-accent-2);
}

.pin-btn {
  width: 2rem;
  height: 2rem;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border: 2px solid var(--color-line);
  border-bottom-width: 3px;
  border-radius: 0.7rem;
  color: var(--color-sub-text);
  background: var(--color-card-bg);
  cursor: pointer;
  transition: all 0.15s ease;

  &:hover {
    background: var(--color-third);
    color: var(--color-main-text);
  }

  svg {
    width: 1rem;
    height: 1rem;
  }
}

.nav-group {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  margin-top: 0.35rem;
}

.nav-row {
  position: relative;
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.5rem;
  border-radius: 0.9rem;
  color: var(--color-sub-text);
  text-decoration: none;
  font-family: var(--font-display);
  font-size: 0.92rem;
  font-weight: 700;
  transition:
    background 0.15s ease,
    color 0.15s ease;
  cursor: pointer;
  white-space: nowrap;

  &:hover {
    background: var(--color-third);
    color: var(--color-main-text);
  }

  &.active {
    background: var(--color-accent-soft);
    color: var(--color-accent-strong);

    .nav-icon {
      background: var(--color-accent);
      color: #163500;
    }
  }

  .nav-icon {
    width: 2.1rem;
    height: 2.1rem;
    border-radius: 0.75rem;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    background: var(--color-third);
    color: var(--color-sub-text);
    transition: all 0.15s ease;

    svg {
      width: 1.15rem;
      height: 1.15rem;
    }
  }

  .nav-label {
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .red-point {
    position: absolute;
    right: 0.55rem;
    top: 0.5rem;
    width: 0.45rem;
    height: 0.45rem;
  }
}

.aside-bottom {
  padding: 0.75rem;
  border-top: 1px solid var(--color-line);
  display: flex;
  flex-direction: column;
  gap: 0.35rem;
}

.account-card {
  display: flex;
  align-items: center;
  gap: 0.65rem;
  padding: 0.65rem;
  border-radius: 0.95rem;
  background: var(--color-card-bg);
  border: 2px solid var(--color-line);
  border-bottom-width: 4px;
  text-decoration: none;
  color: var(--color-main-text);
  transition:
    border-color 0.15s ease,
    transform 0.15s ease;
  margin-bottom: 0.35rem;

  &:hover {
    border-color: var(--color-accent);
  }

  &.guest {
    background: var(--color-accent-soft);
    border-color: transparent;
    border-bottom-color: var(--color-accent);

    .avatar {
      background: var(--color-accent);
      color: #163500;
    }

    .account-name {
      color: var(--color-accent-strong);
    }
  }

  .avatar {
    width: 2.2rem;
    height: 2.2rem;
    border-radius: 999px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    background: var(--color-accent);
    color: #163500;
    font-family: var(--font-display);
    font-weight: 800;
    font-size: 0.85rem;
    flex-shrink: 0;
  }

  .account-text {
    display: flex;
    flex-direction: column;
    min-width: 0;
  }

  .account-name {
    font-size: 0.85rem;
    font-weight: 600;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .account-sub {
    font-size: 0.68rem;
    color: var(--color-sub-text);
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
}

.aside.hidden-span {
  .nav-label,
  .account-text {
    opacity: 0;
    pointer-events: none;
  }

  .nav-row {
    justify-content: center;
  }

  .account-card {
    justify-content: center;
    padding: 0.5rem;
  }
}

.main-content {
  flex: 1;
  min-width: 0;
  position: relative;
  z-index: 1;
  overflow-x: clip;
  padding-top: 4rem;

  &.is-practice {
    padding-top: 0;
    padding-bottom: 0;
  }
}

.top-actions {
  position: fixed;
  top: 0.85rem;
  right: 1.1rem;
  z-index: 80;
  display: flex;
  align-items: center;
  gap: 0.25rem;
  padding: 0.3rem;
  border-radius: 1rem;
  background: var(--color-card-bg);
  border: 2px solid var(--color-line);
  border-bottom-width: 4px;
}

.lang-menu {
  position: absolute;
  right: 0;
  top: calc(100% + 0.55rem);
  z-index: 90;
  width: 10rem;
  max-height: 60vh;
  overflow: auto;
  padding: 0.35rem;
  border-radius: 1rem;
  background: var(--color-card-bg);
  border: 2px solid var(--color-line);
  border-bottom-width: 4px;
  box-shadow: var(--shadow-pop);
  display: flex;
  flex-direction: column;
  gap: 0.15rem;

  button {
    text-align: left;
    padding: 0.5rem 0.65rem;
    border: none;
    border-radius: 0.65rem;
    background: transparent;
    color: var(--color-main-text);
    font-size: 0.85rem;
    font-weight: 600;
    cursor: pointer;

    &:hover,
    &.active {
      background: var(--color-accent-soft);
      color: var(--color-accent-strong);
    }
  }
}

.sync-toast {
  position: fixed;
  top: 1rem;
  left: 50%;
  transform: translateX(-50%);
  z-index: 2000;
  width: max-content;
  max-width: calc(100vw - 2rem);
  cursor: pointer;
}

.mobile-header,
.mobile-bottom-nav {
  display: none;
}

@media (max-width: 768px) {
  .layout {
    display: block;
  }

  .aside,
  .aside.space {
    display: none;
  }

  .mobile-header {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    z-index: 1000;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.5rem;
    height: calc(3.9rem + env(safe-area-inset-top));
    padding: env(safe-area-inset-top) 0.9rem 0;
    background: var(--color-second);
    border-bottom: 2px solid var(--color-line);

    :deep(img) {
      height: 1.7rem;
      width: auto;
    }
  }

  .mobile-header-actions {
    display: flex;
    align-items: center;
    gap: 0.35rem;
    min-width: 0;
  }

  .mobile-account {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    height: 2.55rem;
    padding: 0 0.8rem;
    border-radius: 999px;
    text-decoration: none;
    font-family: var(--font-display);
    font-size: 0.82rem;
    font-weight: 800;
    color: var(--color-main-text);
    background: var(--color-third);
    border: 2px solid var(--color-line);
    border-bottom-width: 4px;
    max-width: 8.5rem;

    svg {
      width: 1rem;
      height: 1rem;
      flex-shrink: 0;
    }

    &.guest {
      color: #163500;
      background: var(--color-accent);
      border-color: transparent;
      border-bottom-color: var(--color-accent-2);
    }

    span {
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
  }

  .mobile-icon-btn {
    width: 2.55rem;
    height: 2.55rem;
    border-radius: 0.85rem;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    background: var(--color-card-bg);
    border: 2px solid var(--color-line);
    border-bottom-width: 4px;
    color: var(--color-main-text);
    cursor: pointer;

    svg {
      width: 1.15rem;
      height: 1.15rem;
    }

    &:active {
      transform: translateY(2px);
      border-bottom-width: 2px;
    }
  }

  .mobile-lang-menu {
    position: absolute;
    right: 0;
    top: calc(100% + 0.5rem);
    z-index: 60;
    width: 11rem;
    max-height: 60vh;
    overflow: auto;
    padding: 0.4rem;
    border-radius: 1rem;
    background: var(--color-card-bg);
    border: 2px solid var(--color-line);
    border-bottom-width: 4px;
    box-shadow: var(--shadow-pop);
    display: flex;
    flex-direction: column;
    gap: 0.15rem;

    button {
      text-align: left;
      padding: 0.55rem 0.65rem;
      border: none;
      border-radius: 0.65rem;
      background: transparent;
      color: var(--color-main-text);
      font-size: 0.85rem;
      font-weight: 600;
      cursor: pointer;

      &:hover,
      &.active {
        background: var(--color-accent-soft);
        color: var(--color-accent-strong);
      }
    }
  }

  .mobile-bottom-nav {
    display: flex;
    gap: 0.25rem;
    position: fixed;
    left: 0;
    right: 0;
    bottom: 0;
    z-index: 1000;
    padding: 0.4rem 0.5rem calc(0.4rem + env(safe-area-inset-bottom));
    background: var(--color-second);
    border-top: 2px solid var(--color-line);
  }

  .mobile-tab {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 0.2rem;
    padding: 0.35rem 0.25rem;
    border-radius: 1rem;
    text-decoration: none;
    color: var(--color-sub-text);
    font-family: var(--font-display);
    font-size: 0.7rem;
    font-weight: 800;
    position: relative;
    min-height: 3.4rem;
    transition:
      color 0.15s ease,
      background 0.15s ease;

    svg {
      width: 1.35rem;
      height: 1.35rem;
    }

    &.active {
      color: var(--color-accent-strong);
      background: var(--color-accent-soft);
    }

    &:active {
      transform: scale(0.97);
    }

    .red-point {
      position: absolute;
      top: 0.3rem;
      right: calc(50% - 1rem);
      width: 0.4rem;
      height: 0.4rem;
    }
  }

  .main-content {
    padding-top: calc(4.6rem + env(safe-area-inset-top));
    padding-bottom: calc(5rem + env(safe-area-inset-bottom));
    min-height: 100vh;
  }

  .main-content.is-practice {
    padding-top: 0;
    padding-bottom: 0;
  }

  .top-actions {
    display: none;
  }

  .sync-toast {
    top: calc(4.5rem + env(safe-area-inset-top));
  }
}

@media (min-width: 769px) {
  .mobile-header,
  .mobile-bottom-nav {
    display: none !important;
  }
}
</style>
