<script setup lang="ts">
import { BaseButton, BaseInput, BasePage, Toast } from '@/base'
import { APP_NAME, Origin } from '@/core/config/env.ts'
import { cloudState } from '@/core/utils/cloud'
import { useAccount } from '@/core/composables/useAccount'
import { nextTick, watch } from 'vue'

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
let formError = $ref('')
let invalidField = $ref('')

function showFormError(message: string, field = '') {
  formError = message
  invalidField = field
  if (field) nextTick(() => document.getElementById(field)?.focus())
}

watch(
  () => authMode,
  () => {
    formError = ''
    invalidField = ''
  }
)

function getRedirectTarget(): string {
  const redirect = typeof route.query.redirect === 'string' ? route.query.redirect : ''
  if (redirect.startsWith('/') && !redirect.startsWith('//')) return redirect
  return '/'
}

async function submit() {
  if (accountLoading.value) return
  formError = ''
  invalidField = ''
  const username = form.username.trim()
  if (!username) return showFormError(t('username_required'), 'login-username')
  if (!form.password) return showFormError(t('password_required'), 'login-password')
  if (form.password.length < 6) return showFormError(t('password_too_short'), 'login-password')
  if (authMode === 'register' && form.password !== form.confirmPassword) {
    return showFormError(t('password_mismatch'), 'login-confirm-password')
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
    showFormError((error as Error)?.message || t('error_occurred'))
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
    <div class="login-page">
      <div class="card login-card">
        <div class="login-brand">
          <div class="brand-mark">TW</div>
          <div class="min-w-0">
            <div class="brand-title gradient-text">{{ APP_NAME }}</div>
            <div class="brand-sub">{{ $t('account_page_desc') }}</div>
          </div>
        </div>

        <template v-if="!cloudState.user">
          <div class="auth-tabs" role="tablist">
            <button
              type="button"
              role="tab"
              :aria-selected="authMode === 'login'"
              :class="{ active: authMode === 'login' }"
              @click="authMode = 'login'"
            >
              {{ $t('login') }}
            </button>
            <button
              type="button"
              role="tab"
              :aria-selected="authMode === 'register'"
              :class="{ active: authMode === 'register' }"
              @click="authMode = 'register'"
            >
              {{ $t('register') }}
            </button>
          </div>

          <form class="form-fields" novalidate @submit.prevent="submit">
            <label class="auth-field" for="login-username">
              <span>{{ $t('username_label') }}</span>
              <BaseInput
                id="login-username"
                name="username"
                v-model="form.username"
                size="large"
                :placeholder="$t('username_placeholder')"
                :max-length="32"
                autocomplete="username"
                :spellcheck="false"
                :error="invalidField === 'login-username'"
                aria-describedby="login-error"
                required
              >
                <template #preIcon><IconFluentPerson20Regular /></template>
              </BaseInput>
            </label>
            <label class="auth-field" for="login-password">
              <span>{{ $t('password_label') }}</span>
              <BaseInput
                id="login-password"
                name="password"
                v-model="form.password"
                type="password"
                size="large"
                :placeholder="$t('password_placeholder')"
                :max-length="128"
                :autocomplete="authMode === 'login' ? 'current-password' : 'new-password'"
                :error="invalidField === 'login-password'"
                aria-describedby="login-error"
                required
              />
            </label>
            <label v-if="authMode === 'register'" class="auth-field" for="login-confirm-password">
              <span>{{ $t('confirm_password_label') }}</span>
              <BaseInput
                id="login-confirm-password"
                name="confirmPassword"
                v-model="form.confirmPassword"
                type="password"
                size="large"
                :placeholder="$t('confirm_password_placeholder')"
                :max-length="128"
                autocomplete="new-password"
                :error="invalidField === 'login-confirm-password'"
                aria-describedby="login-error"
                required
              />
            </label>
            <div id="login-error" class="form-error" aria-live="polite">{{ formError }}</div>
            <BaseButton class="submit-btn" native-type="submit" size="large" :loading="accountLoading">
              {{ authMode === 'login' ? $t('login') : $t('register') }}
            </BaseButton>
            <div class="login-hint">{{ $t('account_register_hint') }}</div>
          </form>
        </template>

        <template v-else>
          <div class="logged-in">
            <div class="avatar">{{ cloudState.user.username.slice(0, 1).toUpperCase() }}</div>
            <div class="logged-name">{{ $t('logged_in_as', { username: cloudState.user.username }) }}</div>
            <div class="logged-actions">
              <BaseButton size="large" class="flex-1" @click="router.push('/')">{{ $t('go_to_app') }}</BaseButton>
              <BaseButton size="large" class="flex-1" :loading="syncLoading" @click="onSyncNow">
                {{ $t('sync_now') }}
              </BaseButton>
              <BaseButton size="large" type="info" class="flex-1" @click="onLogout">{{ $t('logout') }}</BaseButton>
            </div>
            <NuxtLink to="/setting?index=6" class="login-link">{{ $t('account_sync') }}</NuxtLink>
          </div>
        </template>

        <div class="login-footer">
          <NuxtLink to="/setting?index=5">{{ $t('account_import_zip_hint') }}</NuxtLink>
        </div>
      </div>
    </div>
  </BasePage>
</template>

<style scoped lang="scss">
.login-page {
  position: relative;
  display: flex;
  justify-content: center;
  padding: clamp(1rem, 5vh, 3.5rem) 0 2rem;
}

.login-card {
  position: relative;
  z-index: 1;
  width: 100%;
  max-width: 29rem;
  padding: 1.75rem;
  display: flex;
  flex-direction: column;
  gap: 1.1rem;
  margin-bottom: 0;
}

.login-brand {
  display: flex;
  align-items: center;
  gap: 0.85rem;
}

.brand-mark {
  width: 3.25rem;
  height: 3.25rem;
  border-radius: 1.05rem;
  background: var(--color-accent);
  color: var(--color-accent-ink);
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: var(--font-display);
  font-weight: 800;
  font-size: 1.05rem;
  letter-spacing: -0.03em;
  flex-shrink: 0;
  border-bottom: 4px solid var(--color-accent-2);
}

.brand-title {
  font-family: var(--font-display);
  font-size: 1.5rem;
  font-weight: 800;
  letter-spacing: -0.02em;
  line-height: 1.2;
}

.brand-sub {
  margin-top: 0.2rem;
  font-size: 0.82rem;
  color: var(--color-sub-text);
  line-height: 1.5;
}

.auth-tabs {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0.3rem;
  padding: 0.3rem;
  border-radius: 1rem;
  background: var(--color-third);
  border: 2px solid var(--color-line);

  button {
    border: none;
    background: transparent;
    color: var(--color-sub-text);
    font-family: var(--font-display);
    font-size: 0.9rem;
    font-weight: 800;
    padding: 0.55rem 0.75rem;
    min-height: 44px;
    white-space: nowrap;
    border-radius: 0.75rem;
    cursor: pointer;
    transition:
      background 0.15s ease,
      color 0.15s ease;

    &.active {
      color: var(--color-accent-strong);
      background: var(--color-card-bg);
    }
  }
}

.form-fields {
  display: flex;
  flex-direction: column;
  gap: 0.9rem;
  min-width: 0;
}

.auth-field {
  display: flex;
  flex-direction: column;
  gap: 0.4rem;
  min-width: 0;
  font-size: 0.9rem;
  font-weight: 600;
}

.form-error {
  min-height: 1.5rem;
  color: var(--color-red-strong);
  font-size: 0.85rem;
  line-height: 1.5;
  overflow-wrap: anywhere;
}

.submit-btn {
  width: 100%;
  margin-top: 0.1rem;
}

.login-hint {
  font-size: 0.78rem;
  color: var(--color-sub-text);
  line-height: 1.55;
}

.logged-in {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.85rem;
  text-align: center;
}

.avatar {
  width: 3.5rem;
  height: 3.5rem;
  border-radius: 999px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--color-accent);
  color: var(--color-accent-ink);
  font-family: var(--font-display);
  font-size: 1.3rem;
  font-weight: 800;
  border-bottom: 4px solid var(--color-accent-2);
}

.logged-name {
  font-size: 0.95rem;
  font-weight: 600;
  color: var(--color-main-text);
  overflow-wrap: anywhere;
  max-width: 100%;
}

.logged-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  width: 100%;

  :deep(.base-button) {
    margin-left: 0 !important;
  }
}

.login-link {
  font-family: var(--font-display);
  font-size: 0.85rem;
  font-weight: 800;
  color: var(--color-accent-strong);
}

.login-footer {
  border-top: 2px solid var(--color-line);
  padding-top: 0.85rem;
  font-size: 0.78rem;
  color: var(--color-sub-text);
  text-align: center;

  a {
    color: var(--color-sub-text);
    font-weight: 600;

    &:hover {
      color: var(--color-accent-strong);
    }
  }
}

@media (max-width: 768px) {
  .login-page {
    padding: 1.25rem 0 1.5rem;
  }

  .login-card {
    padding: clamp(1rem, 4vw, 1.5rem);
    gap: 0.9rem;
  }

  .logged-actions {
    flex-direction: column;

    :deep(.base-button) {
      width: 100%;
    }
  }
}
</style>
