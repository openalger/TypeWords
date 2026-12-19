<script setup lang="ts">
import { BaseButton, BaseInput, BasePage, Toast } from '@/base'
import { APP_NAME, Origin } from '@/core/config/env.ts'
import { cloudState } from '@/core/utils/cloud'
import { useAccount } from '@/core/composables/useAccount'

const { t } = useI18n()
const route = useRoute()
const router = useRouter()

const title = t('account_sync') + ' - ' + APP_NAME
useSeoMeta({
  title,
  description: t('account_page_desc'),
  ogTitle: title,
  ogDescription: t('account_page_desc'),
  ogUrl: Origin + route.fullPath,
  twitterTitle: title,
  twitterDescription: t('account_page_desc'),
})

const { loading: accountLoading, login, register, logout, syncLoading, syncNow } = useAccount()

let authMode = $ref<'login' | 'register'>('login')
let form = $ref({ username: '', password: '', confirmPassword: '' })

function getRedirectTarget(): string {
  const redirect = typeof route.query.redirect === 'string' ? route.query.redirect : ''
  if (redirect.startsWith('/') && !redirect.startsWith('//')) return redirect
  return '/words'
}

async function submit() {
  const username = form.username.trim()
  if (!username) return Toast.error(t('username_required'))
  if (!form.password) return Toast.error(t('password_required'))
  if (form.password.length < 6) return Toast.error(t('password_too_short'))
  if (authMode === 'register' && form.password !== form.confirmPassword) {
    return Toast.error(t('password_mismatch'))
  }
  try {
    if (authMode === 'login') {
      await login(username, form.password)
      Toast.success(t('login_success'))
    } else {
      await register(username, form.password)
      Toast.success(t('register_success'))
    }
    form = { username: '', password: '', confirmPassword: '' }
    await router.replace(getRedirectTarget())
  } catch (error) {
    Toast.error((error as Error)?.message || t('error_occurred'))
  }
}

async function onLogout() {
  try {
    await logout()
    Toast.success(t('logout_success'))
  } catch (error) {
    Toast.error((error as Error)?.message || t('error_occurred'))
  }
}

async function onSyncNow() {
  const ok = await syncNow()
  if (ok) Toast.success(t('sync_success_now'))
  else Toast.error(t('sync_error_with_msg') + (cloudState.statusMessage || ''))
}
</script>

<template>
  <BasePage>
    <div class="login-page center">
      <div class="card login-card flex flex-col gap-4">
        <div class="text-2xl font-bold text-center">{{ APP_NAME }}</div>
        <div class="text-sm color-gray text-center">{{ $t('account_page_desc') }}</div>

        <template v-if="!cloudState.user">
          <div class="flex gap-2 justify-center">
            <BaseButton
              size="large"
              :type="authMode === 'login' ? 'primary' : 'info'"
              @click="authMode = 'login'"
              >{{ $t('login') }}</BaseButton
            >
            <BaseButton
              size="large"
              :type="authMode === 'register' ? 'primary' : 'info'"
              @click="authMode = 'register'"
              >{{ $t('register') }}</BaseButton
            >
          </div>
          <div class="flex flex-col gap-3">
            <BaseInput
              v-model="form.username"
              size="large"
              :placeholder="$t('username_placeholder')"
              :max-length="32"
            />
            <BaseInput
              v-model="form.password"
              type="password"
              size="large"
              :placeholder="$t('password_placeholder')"
              :max-length="128"
              @enter="submit"
            />
            <BaseInput
              v-if="authMode === 'register'"
              v-model="form.confirmPassword"
              type="password"
              size="large"
              :placeholder="$t('confirm_password_placeholder')"
              :max-length="128"
              @enter="submit"
            />
          </div>
          <BaseButton size="large" :loading="accountLoading" @click="submit">{{
            authMode === 'login' ? $t('login') : $t('register')
          }}</BaseButton>
          <div class="text-sm color-gray">{{ $t('account_register_hint') }}</div>
        </template>

        <template v-else>
          <div class="text-green font-bold text-center">
            {{ $t('logged_in_as', { username: cloudState.user.username }) }}
          </div>
          <div class="flex gap-2 justify-center flex-wrap">
            <BaseButton size="large" @click="router.push('/words')">{{ $t('go_to_app') }}</BaseButton>
            <BaseButton size="large" :loading="syncLoading" @click="onSyncNow">{{ $t('sync_now') }}</BaseButton>
            <BaseButton size="large" @click="onLogout">{{ $t('logout') }}</BaseButton>
          </div>
          <div class="text-sm text-center">
            <NuxtLink to="/setting?index=6">{{ $t('account_sync') }}</NuxtLink>
          </div>
        </template>

        <div class="text-sm color-gray text-center">
          <NuxtLink to="/setting?index=5">{{ $t('account_import_zip_hint') }}</NuxtLink>
        </div>
      </div>
    </div>
  </BasePage>
</template>

<style scoped lang="scss">
.login-page {
  padding-top: 10vh;
}

.login-card {
  width: 26rem;
  max-width: 92vw;
  padding: 2rem;
}
</style>
