<script setup lang="ts">
import { defineAsyncComponent, nextTick, ref, watch } from 'vue'
import { useSettingStore } from '@/core/stores/setting'
import { getShortcutKey, useEventListener } from '@/core/hooks/event'
import { checkAndUpgradeSaveDict, checkAndUpgradeSaveSetting, cloneDeep, isEmpty, loadJsLib } from '@/core/utils'
import { BaseButton, BaseInput, BasePage, PopConfirm, Toast, UploadButton } from '@/base'
import { useBaseStore } from '@/core/stores/base'
import {
  APP_NAME,
  APP_VERSION,
  BACKUP_INDEX_KEY,
  DefaultShortcutKeyMap,
  LIB_JS_URL,
  LOCAL_FILE_KEY,
  Origin,
} from '@/core/config/env'
import { del, get, set } from 'idb-keyval'
import { useRuntimeStore } from '@/core/stores/runtime'
import { useExport } from '@/core/hooks/export'
import Log from '@/components/setting/Log.vue'
import About from '@/components/About.vue'
import CommonSetting from '@/components/setting/CommonSetting.vue'
import FsrsSetting from '@/components/setting/FsrsSetting.vue'
import ArticleSetting from '@/components/setting/ArticleSetting.vue'
import WordSetting from '@/components/setting/WordSetting.vue'
import SoundSetting from '@/components/setting/SoundSetting.vue'
import { checkAndUpgradePracticeWordCache, PRACTICE_ARTICLE_CACHE, PRACTICE_WORD_CACHE } from '@/core/utils/cache'
import { useDataSyncPersistence } from '@/core/composables/useDataSyncPersistence'
import SettingItem from '@/components/setting/SettingItem.vue'
import { Cloud, cloudState } from '@/core/utils/cloud'
import { useAccount } from '@/core/composables/useAccount'
import BackupGateDialog from '@/components/dialog/BackupGateDialog.vue'

import { useRoute } from 'vue-router'
import type { BackupData, Snapshot } from '@/core'

const Dialog = defineAsyncComponent(() => import('@/base/dialog/Dialog.vue'))

type HistoryBackupIndexItem = {
  hash: string
  key: string
  createdAt: number
}

type HistoryBackupMeta = HistoryBackupIndexItem & {
  previousHash?: string | null
}

let route = useRoute()
const { t } = useI18n()
let title = APP_NAME + t('setting_page_title_suffix')
useSeoMeta({
  title: title,
  description: title,
  ogTitle: title,
  ogDescription: title,
  ogUrl: Origin + route.fullPath,
  twitterTitle: title,
  twitterDescription: title,
})

let tabIndex = $ref(Math.min(9, Math.max(0, Number(route.query.index) || 0)))
const router = useRouter()
const settingTabs = [
  'general_settings',
  'fsrs_settings',
  'word_settings',
  'article_settings',
  'sound_settings',
  'data_management',
  'account_sync',
  'shortcut_settings',
  'update_log',
  'about',
]
watch(
  () => route.query.index,
  value => {
    tabIndex = Math.min(9, Math.max(0, Number(value) || 0))
  }
)
watch(
  () => tabIndex,
  value => {
    if (Number(route.query.index ?? 0) !== value) router.replace({ query: { ...route.query, index: String(value) } })
  }
)
const settingStore = useSettingStore()
const runtimeStore = useRuntimeStore()
const store = useBaseStore()
const dataSyncPersistence = useDataSyncPersistence()

const config = useRuntimeConfig()
const gitLastCommitHash = ref(config?.public?.latestCommitHash)
const gitLastCommitTime = ref(config?.public?.latestCommitTime)

let editShortcutKey = $ref('')

const disabledDefaultKeyboardEvent = $computed(() => {
  return editShortcutKey && tabIndex === 7
})

// 监听编辑快捷键状态变化，自动聚焦输入框
watch(
  () => editShortcutKey,
  newVal => {
    if (newVal) {
      // 使用nextTick确保DOM已更新
      nextTick(() => {
        focusShortcutInput()
      })
    }
  }
)

useEventListener('keydown', (e: KeyboardEvent) => {
  if (!disabledDefaultKeyboardEvent) return

  // 确保阻止浏览器默认行为
  e.preventDefault()
  e.stopPropagation()

  let shortcutKey = getShortcutKey(e)

  // console.log('e', e, e.keyCode, e.ctrlKey, e.altKey, e.shiftKey)
  // console.log('key', shortcutKey)

  // if (shortcutKey[shortcutKey.length-1] === '+') {
  //   settingStore.shortcutKeyMap[editShortcutKey] = DefaultShortcutKeyMap[editShortcutKey]
  //   return ElMessage.warning('设备失败！')
  // }

  if (editShortcutKey) {
    if (shortcutKey === 'Delete') {
      settingStore.shortcutKeyMap[editShortcutKey] = ''
    } else {
      // 忽略单独的修饰键
      if (
        shortcutKey === 'Ctrl+' ||
        shortcutKey === 'Alt+' ||
        shortcutKey === 'Shift+' ||
        e.key === 'Control' ||
        e.key === 'Alt' ||
        e.key === 'Shift'
      ) {
        return
      }

      for (const [k, v] of Object.entries(settingStore.shortcutKeyMap)) {
        if (v === shortcutKey && k !== editShortcutKey) {
          settingStore.shortcutKeyMap[editShortcutKey] = DefaultShortcutKeyMap[editShortcutKey]
          return Toast.warning(t('shortcut_key_duplicate'))
        }
      }
      settingStore.shortcutKeyMap[editShortcutKey] = shortcutKey
    }
  }
})

function handleInputBlur() {
  // 输入框失焦时结束编辑状态
  editShortcutKey = ''
}

function focusShortcutInput() {
  // 找到当前正在编辑的快捷键输入框
  const inputElements = document.querySelectorAll('.set-key input')
  if (inputElements && inputElements.length > 0) {
    // 聚焦第一个找到的输入框
    const inputElement = inputElements[0] as HTMLInputElement
    inputElement.focus()
  }
}

// 快捷键中文名称映射
function getShortcutKeyName(key: string): string {
  const shortcutKeyNameMap: Record<string, string> = {
    ShowWord: t('shortcut_show_word'),
    EditArticle: t('shortcut_edit_article'),
    Next: t('shortcut_next'),
    Previous: t('shortcut_previous'),
    Ignore: t('shortcut_ignore'),
    ToggleSimple: t('shortcut_toggle_simple'),
    ToggleCollect: t('shortcut_toggle_collect'),
    CollectToDict: t('collect_to_dict'),
    NextChapter: t('shortcut_next_chapter'),
    PreviousChapter: t('shortcut_previous_chapter'),
    NextStep: t('shortcut_next_step'),
    RepeatChapter: t('shortcut_repeat_chapter'),
    DictationChapter: t('shortcut_dictation_chapter'),
    PlayWordPronunciation: t('shortcut_play_word_pronunciation'),
    ToggleShowTranslate: t('shortcut_toggle_show_translate'),
    ToggleDictation: t('shortcut_toggle_dictation'),
    ToggleTheme: t('shortcut_toggle_theme'),
    ToggleConciseMode: t('shortcut_toggle_concise_mode'),
    ToggleToolbar: t('shortcut_toggle_toolbar'),
    TogglePanel: t('shortcut_toggle_panel'),
    RandomWrite: t('shortcut_random_write'),
    KnowWord: t('shortcut_know_word'),
    UnknownWord: t('shortcut_unknown_word'),
    MasteredWord: t('shortcut_mastered_word'),
    ChooseA: t('shortcut_choose_a'),
    ChooseB: t('shortcut_choose_b'),
    ChooseC: t('shortcut_choose_c'),
    ChooseD: t('shortcut_choose_d'),
    WordTestingNext: '单词测试下一个',
    SelfTestingChooseA: t('shortcut_self_testing_choose_a'),
    SelfTestingChooseB: t('shortcut_self_testing_choose_b'),
    SelfTestingChooseC: t('shortcut_self_testing_choose_c'),
    SelfTestingChooseD: t('shortcut_self_testing_choose_d'),
    PlaySentence1: t('shortcut_play_sentence_1'),
    PlaySentence2: t('shortcut_play_sentence_2'),
    PlaySentence3: t('shortcut_play_sentence_3'),
    PlaySentence4: t('shortcut_play_sentence_4'),
    PlaySentence5: t('shortcut_play_sentence_5'),
    PlaySentence6: t('shortcut_play_sentence_6'),
    PlaySentence7: t('shortcut_play_sentence_7'),
    PlaySentence8: t('shortcut_play_sentence_8'),
    PlaySentence9: t('shortcut_play_sentence_9'),
  }

  return shortcutKeyNameMap[key] || key
}

function resetShortcutKeyMap() {
  editShortcutKey = ''
  settingStore.shortcutKeyMap = cloneDeep(DefaultShortcutKeyMap)
  Toast.success(t('restore_success'))
}

let importLoading = $ref(false)

const { loading: exportLoading, exportData } = useExport()

function upgradeImportedPracticeWordCache(data: BackupData['val']) {
  data[PRACTICE_WORD_CACHE.key] = checkAndUpgradePracticeWordCache(data[PRACTICE_WORD_CACHE.key], data.setting.val)
}

async function importJson(str: string) {
  importLoading = true
  let obj: BackupData = {
    version: -1,
    val: {
      setting: {},
      dict: {},
      [PRACTICE_WORD_CACHE.key]: null,
      [PRACTICE_ARTICLE_CACHE.key]: null,
      // @deprecated 大版本5废弃
      [APP_VERSION.key]: null,
    },
  }
  try {
    obj = JSON.parse(str)
    let data = obj.val
    data.dict.val = await checkAndUpgradeSaveDict(data.dict)
    data.setting.val = await checkAndUpgradeSaveSetting(data.setting)
    upgradeImportedPracticeWordCache(data)
    //老版本兼容逻辑
    if (obj.version === 4) {
      if (!isEmpty(data?.[APP_VERSION.key])) {
        data.setting.val.webAppVersion = data?.[APP_VERSION.key]
      }
    }
    //需在调同步方法前面，同步方法可能报错
    let hasRemote = Cloud.check()
    runtimeStore.globalLoading = true
    const pushOk = await dataSyncPersistence.forcePushLocalDataToRemote(data)
    runtimeStore.globalLoading = false
    if (pushOk) {
      Toast.success(t('import_success_overwrite_remote'))
    } else {
      Toast.success(hasRemote ? t('import_success_push_failed') : t('import_success'))
    }
    runtimeStore.isNew = APP_VERSION.version > Number(data.setting?.val?.webAppVersion ?? APP_VERSION.version)
    data.setting.val.load = true
    settingStore.setState(data.setting.val)
    data.dict.val.load = true
    store.setState(data.dict.val)
    showBackupGate = false
  } catch (err) {
    return Toast.error(t('import_failed'))
  } finally {
    importLoading = false
  }
}

async function importData(e) {
  importLoading = true
  let file = e.target.files[0]
  if (!file) return (importLoading = false)
  if (file.name.endsWith('.json')) {
    let reader = new FileReader()
    reader.onload = function (v) {
      let str: any = v.target.result
      if (str) {
        importJson(str)
      }
    }
    reader.readAsText(file)
  } else if (file.name.endsWith('.zip')) {
    try {
      const JSZip = await loadJsLib('JSZip', LIB_JS_URL.JSZIP)
      const zip = await JSZip.loadAsync(file)

      const dataFile = zip.file('data.json')
      if (!dataFile) {
        return Toast.error(t('missing_data_json'))
      }

      const mp3Folder = zip.folder('mp3')
      if (mp3Folder) {
        const records: { id: string; file: Blob }[] = []
        for (const filename in zip.files) {
          if (filename.startsWith('mp3/') && filename.endsWith('.mp3')) {
            const entry = zip.file(filename)
            if (!entry) continue
            const blob = await entry.async('blob')
            const id = filename.replace(/^mp3\//, '').replace(/\.mp3$/, '')
            records.push({ id, file: blob })
          }
        }
        await set(LOCAL_FILE_KEY, records)
      }

      const str = await dataFile.async('string')
      await importJson(str)
    } catch (e) {
      Toast.error(e?.message || e || t('import_failed'))
    } finally {
      importLoading = false
    }
  } else {
    Toast.error(t('unsupported_file_type'))
  }
  importLoading = false
}

let showBackupGate = $ref(false)
let showHistoryDialog = $ref(false)
let pendingNextAction = $ref<'import' | 'restore_history' | ''>('')
let historyBackups = $ref<HistoryBackupMeta[]>([])
let restoreTarget = $ref<HistoryBackupMeta | null>(null)
let restoreLoading = $ref(false)

const { loading: accountLoading, syncLoading, login, register, logout, syncNow, changePassword } = useAccount()

let authMode = $ref<'login' | 'register'>('login')
let authForm = $ref({ username: '', password: '', confirmPassword: '' })
let pwdForm = $ref({ oldPassword: '', newPassword: '', confirmPassword: '' })

async function submitAuth() {
  const username = authForm.username.trim()
  if (!username) return Toast.error(t('username_required'))
  if (!authForm.password) return Toast.error(t('password_required'))
  if (authForm.password.length < 6) return Toast.error(t('password_too_short'))
  if (authMode === 'register' && authForm.password !== authForm.confirmPassword) {
    return Toast.error(t('password_mismatch'))
  }
  try {
    if (authMode === 'login') {
      await login(username, authForm.password)
      Toast.success(t('login_success'))
    } else {
      await register(username, authForm.password)
      Toast.success(t('register_success'))
    }
    authForm = { username: '', password: '', confirmPassword: '' }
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
  else Toast.error(t('sync_error_with_msg') + (Cloud.getStatus().statusMessage || ''))
}

async function submitChangePassword() {
  if (!pwdForm.oldPassword) return Toast.error(t('old_password_required'))
  if (pwdForm.newPassword.length < 6) return Toast.error(t('password_too_short'))
  if (pwdForm.newPassword !== pwdForm.confirmPassword) return Toast.error(t('password_mismatch'))
  try {
    await changePassword(pwdForm.oldPassword, pwdForm.newPassword)
    pwdForm = { oldPassword: '', newPassword: '', confirmPassword: '' }
    Toast.success(t('change_password_success'))
  } catch (error) {
    Toast.error((error as Error)?.message || t('error_occurred'))
  }
}

function openGate(type) {
  pendingNextAction = type
  showBackupGate = true
}

async function openHistoryDialog() {
  const raw = (await get(BACKUP_INDEX_KEY)) as HistoryBackupIndexItem[] | undefined
  const index = Array.isArray(raw)
    ? raw.filter(item => item && typeof item.hash === 'string' && typeof item.key === 'string')
    : []
  const items: HistoryBackupMeta[] = []
  for (const item of index) {
    const snapshot = (await get(item.key)) as { meta?: { previousHash?: string | null } } | undefined
    items.push({
      ...item,
      previousHash: snapshot?.meta?.previousHash ?? null,
    })
  }
  historyBackups = items.sort((a, b) => b.createdAt - a.createdAt)
  showHistoryDialog = true
}

function formatHistoryTime(timestamp: number): string {
  return new Date(timestamp).toLocaleString()
}

function openHistoryRestoreGate(item: HistoryBackupMeta) {
  restoreTarget = item
  openGate('restore_history')
}

async function restoreHistoryData() {
  if (!restoreTarget) return
  if (restoreLoading) return
  restoreLoading = true
  try {
    const { data: val }: Snapshot = await get(restoreTarget.key)
    let data: BackupData['val'] = {
      setting: JSON.parse(val.setting),
      dict: JSON.parse(val.dict),
      [PRACTICE_WORD_CACHE.key]: JSON.parse(val[PRACTICE_WORD_CACHE.key]),
      [PRACTICE_ARTICLE_CACHE.key]: JSON.parse(val[PRACTICE_ARTICLE_CACHE.key]),
    }
    data.dict.val = await checkAndUpgradeSaveDict(data.dict)
    data.setting.val = await checkAndUpgradeSaveSetting(data.setting)
    upgradeImportedPracticeWordCache(data)

    //需在调同步方法前面，同步方法可能报错
    let hasRemote = Cloud.check()
    runtimeStore.globalLoading = true
    const pushOk = await dataSyncPersistence.forcePushLocalDataToRemote(data)
    runtimeStore.globalLoading = false
    if (pushOk) {
      Toast.success(t('history_restore_success_overwrite_remote'))
    } else {
      Toast.success(hasRemote ? t('history_restore_success_push_failed') : t('restore_success_short'))
    }
    runtimeStore.isNew = APP_VERSION.version > Number(data.setting?.val?.webAppVersion ?? APP_VERSION.version)
    data.setting.val.load = true
    settingStore.setState(data.setting.val)
    data.dict.val.load = true
    store.setState(data.dict.val)
    showBackupGate = false
    showHistoryDialog = false
  } catch (error) {
    Toast.error(t('restore_failed') + ((error as Error)?.message ?? String(error)))
  } finally {
    restoreLoading = false
  }
}

async function clearAllData() {
  await dataSyncPersistence.clear()
  try {
    await del(LOCAL_FILE_KEY)
  } catch {
    // ignore local file cleanup failure
  }
  if (Cloud.check()) {
    try {
      await Cloud.deleteAllFiles()
    } catch {
      // ignore remote file cleanup failure
    }
  }
  Cloud.setStatus('idle')
  Toast.success(t('clear_success'))
}

function disable360() {
  let disabled = localStorage.getItem('disable360')
  if (disabled) {
    localStorage.removeItem('disable360')
    Toast.success('已清除')
  } else {
    localStorage.setItem('disable360', '1')
    Toast.success('已设置')
  }
}
</script>

<template>
  <BasePage>
    <div class="setting card flex flex-col">
      <div class="setting-head">
        <h1 class="page-title">{{ $t('setting') }}</h1>
        <label class="mobile-setting-picker">
          <span>{{ $t('setting_section') }}</span>
          <select v-model.number="tabIndex">
            <option v-for="(key, index) in settingTabs" :key="key" :value="index">{{ $t(key) }}</option>
          </select>
        </label>
      </div>
      <div class="setting-layout">
        <div class="left">
          <div class="tabs">
            <button
              type="button"
              class="tab"
              :aria-pressed="tabIndex === 0"
              :class="tabIndex === 0 && 'active'"
              @click="tabIndex = 0"
            >
              <IconFluentSettings20Regular />
              <span>{{ $t('general_settings') }}</span>
            </button>
            <button
              type="button"
              class="tab"
              :aria-pressed="tabIndex === 1"
              :class="tabIndex === 1 && 'active'"
              @click="tabIndex = 1"
            >
              <IconFluentBot20Regular />
              <span>{{ $t('fsrs_settings') }}</span>
            </button>
            <button
              type="button"
              class="tab"
              :aria-pressed="tabIndex === 2"
              :class="tabIndex === 2 && 'active'"
              @click="tabIndex = 2"
            >
              <IconFluentTextUnderlineDouble20Regular />
              <span>{{ $t('word_settings') }}</span>
            </button>
            <button
              type="button"
              class="tab"
              :aria-pressed="tabIndex === 3"
              :class="tabIndex === 3 && 'active'"
              @click="tabIndex = 3"
            >
              <IconFluentBookLetter20Regular />
              <span>{{ $t('article_settings') }}</span>
            </button>
            <button
              type="button"
              class="tab"
              :aria-pressed="tabIndex === 4"
              :class="tabIndex === 4 && 'active'"
              @click="tabIndex = 4"
            >
              <IconClarityVolumeUpLine />
              <span>{{ $t('sound_settings') }}</span>
            </button>
            <button
              type="button"
              class="tab"
              :aria-pressed="tabIndex === 5"
              :class="tabIndex === 5 && 'active'"
              @click="tabIndex = 5"
            >
              <IconFluentDatabasePerson20Regular />
              <span>{{ $t('data_management') }}</span>
            </button>

            <button
              type="button"
              class="tab"
              :aria-pressed="tabIndex === 6"
              :class="tabIndex === 6 && 'active'"
              @click="tabIndex = 6"
            >
              <IconFluentCloudSync20Regular />
              <span>{{ $t('account_sync') }}</span>
              <span class="red-point" v-if="runtimeStore.isError"></span>
            </button>
            <button
              type="button"
              class="tab"
              :aria-pressed="tabIndex === 7"
              :class="tabIndex === 7 && 'active'"
              @click="tabIndex = 7"
            >
              <IconFluentKeyboardLayoutFloat20Regular />
              <span>{{ $t('shortcut_settings') }}</span>
            </button>
            <button
              type="button"
              class="tab"
              :aria-pressed="tabIndex === 8"
              :class="tabIndex === 8 && 'active'"
              @click="tabIndex = 8"
            >
              <IconFluentTextBulletListSquare20Regular />
              <span>{{ $t('update_log') }}</span>
            </button>
            <button
              type="button"
              class="tab"
              :aria-pressed="tabIndex === 9"
              :class="tabIndex === 9 && 'active'"
              @click="tabIndex = 9"
            >
              <IconFluentPerson20Regular />
              <span>{{ $t('about') }}</span>
            </button>
          </div>
        </div>
        <div class="content" :aria-label="$t(settingTabs[tabIndex])">
          <CommonSetting v-if="tabIndex === 0" />
          <FsrsSetting v-if="tabIndex === 1" />
          <WordSetting v-if="tabIndex === 2" />
          <ArticleSetting v-if="tabIndex === 3" />
          <SoundSetting v-if="tabIndex === 4" />

          <div v-if="tabIndex === 5">
            <!--            导出数据-->
            <SettingItem
              :title="$t('export_data_title')"
              :desc="$t('data_saved_locally') + $t('export_data_desc_suffix', { appName: APP_NAME })"
            >
              <BaseButton size="large" :loading="exportLoading" @click="exportData()">{{
                $t('export_data_backup')
              }}</BaseButton>
            </SettingItem>
            <div class="muted text-sm">{{ $t('export_zip_hint') }}</div>
            <div class="line my-3"></div>

            <!--            导入数据-->
            <SettingItem :title="$t('import_data_title')">
              <BaseButton size="large" @click="openGate('import')" :loading="importLoading">{{
                $t('import_data_restore')
              }}</BaseButton>
            </SettingItem>
            <i18n-t keypath="import_overwrite_warning" tag="span">
              <strong class="color-red">{{ $t('complete_overflow') }}</strong>
            </i18n-t>

            <div class="line my-3"></div>
            <SettingItem :title="$t('other')"> </SettingItem>
            <div class="data-actions">
              <BaseButton type="info" size="large" @click="openHistoryDialog">{{ $t('history_data') }}</BaseButton>
              <PopConfirm :title="$t('clear_all_data_confirm')" @confirm="clearAllData">
                <BaseButton type="info" class="danger-action" size="large">{{ $t('clear_all_data') }}</BaseButton>
              </PopConfirm>
              <PopConfirm
                title="不要乱点，点击后会使导出功能失效，仅适用于： Mac 版本 360 极速浏览器"
                @confirm="disable360"
              >
                <BaseButton size="large" type="info">跳过导出</BaseButton>
              </PopConfirm>
            </div>
          </div>

          <div v-if="tabIndex === 6" class="account-panel">
            <SettingItem :title="$t('account_sync')" :desc="$t('account_sync_desc')">
              <div v-if="cloudState.user" class="text-sm">
                <span class="text-green font-bold">{{
                  $t('logged_in_as', { username: cloudState.user.username })
                }}</span>
              </div>
              <div v-else class="text-sm color-gray">{{ $t('sync_not_logged_in') }}</div>
            </SettingItem>

            <template v-if="!cloudState.user">
              <div class="account-box">
                <div class="flex gap-2 mb-4">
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
                <div class="account-fields">
                  <BaseInput
                    name="username"
                    autocomplete="username"
                    :spellcheck="false"
                    :aria-label="$t('username_label')"
                    v-model="authForm.username"
                    size="large"
                    :placeholder="$t('username_placeholder')"
                    :max-length="32"
                  />
                  <BaseInput
                    name="password"
                    :autocomplete="authMode === 'login' ? 'current-password' : 'new-password'"
                    :aria-label="$t('password_label')"
                    v-model="authForm.password"
                    type="password"
                    size="large"
                    :placeholder="$t('password_placeholder')"
                    :max-length="128"
                    @enter="submitAuth"
                  />
                  <BaseInput
                    v-if="authMode === 'register'"
                    autocomplete="new-password"
                    :aria-label="$t('confirm_password_label')"
                    v-model="authForm.confirmPassword"
                    type="password"
                    size="large"
                    :placeholder="$t('confirm_password_placeholder')"
                    :max-length="128"
                    @enter="submitAuth"
                  />
                  <div>
                    <BaseButton size="large" :loading="accountLoading" @click="submitAuth">{{
                      authMode === 'login' ? $t('login') : $t('register')
                    }}</BaseButton>
                  </div>
                </div>
                <div class="text-sm color-gray mt-3">{{ $t('account_register_hint') }}</div>
              </div>
            </template>

            <template v-else>
              <div class="account-box">
                <div class="flex gap-2 mb-4 flex-wrap">
                  <BaseButton size="large" :loading="syncLoading" @click="onSyncNow">{{ $t('sync_now') }}</BaseButton>
                  <PopConfirm :title="$t('logout_confirm')" @confirm="onLogout">
                    <BaseButton size="large">{{ $t('logout') }}</BaseButton>
                  </PopConfirm>
                </div>
                <div class="text-sm mb-2">
                  <span v-if="cloudState.status === 'success'" class="text-green">{{ $t('sync_status_running') }}</span>
                  <span v-else-if="cloudState.status === 'error'" class="text-red">
                    {{ $t('sync_status_failed')
                    }}{{ cloudState.statusMessage ? `（${cloudState.statusMessage}）` : '' }}
                  </span>
                  <span v-else-if="cloudState.status === 'syncing'">{{ $t('sync_status_syncing') }}</span>
                </div>
                <div class="line my-3"></div>
                <div class="font-bold mb-2">{{ $t('change_password') }}</div>
                <div class="account-fields">
                  <BaseInput
                    autocomplete="current-password"
                    :aria-label="$t('old_password_placeholder')"
                    v-model="pwdForm.oldPassword"
                    type="password"
                    size="large"
                    :placeholder="$t('old_password_placeholder')"
                    :max-length="128"
                  />
                  <BaseInput
                    autocomplete="new-password"
                    :aria-label="$t('new_password_placeholder')"
                    v-model="pwdForm.newPassword"
                    type="password"
                    size="large"
                    :placeholder="$t('new_password_placeholder')"
                    :max-length="128"
                  />
                  <BaseInput
                    autocomplete="new-password"
                    :aria-label="$t('confirm_password_label')"
                    v-model="pwdForm.confirmPassword"
                    type="password"
                    size="large"
                    :placeholder="$t('confirm_password_placeholder')"
                    :max-length="128"
                    @enter="submitChangePassword"
                  />
                  <div>
                    <BaseButton size="large" :loading="accountLoading" @click="submitChangePassword">{{
                      $t('change_password')
                    }}</BaseButton>
                  </div>
                </div>
              </div>
            </template>

            <div class="text-sm color-gray mt-4">{{ $t('account_import_zip_hint') }}</div>
            <div class="mt-2">
              <BaseButton size="large" @click="tabIndex = 5">{{ $t('go_data_management') }}</BaseButton>
            </div>
          </div>

          <div class="body" v-if="tabIndex === 7">
            <div class="row">
              <label class="main-title">{{ $t('function') }}</label>
              <div class="wrapper">{{ $t('shortcut_key') }}</div>
            </div>
            <div class="scroll">
              <div class="row" v-for="item of Object.entries(settingStore.shortcutKeyMap)" :key="item[0]">
                <label class="item-title">{{ getShortcutKeyName(item[0]) }}</label>
                <div
                  class="wrapper"
                  role="button"
                  tabindex="0"
                  @keydown.enter.prevent="editShortcutKey = item[0]"
                  @keydown.space.prevent="editShortcutKey = item[0]"
                  @click="editShortcutKey = item[0]"
                >
                  <div class="set-key" v-if="editShortcutKey === item[0]">
                    <input
                      ref="shortcutInput"
                      :value="item[1] ? item[1] : $t('no_shortcut_set')"
                      readonly
                      type="text"
                      @blur="handleInputBlur"
                    />
                    <span @click.stop="editShortcutKey = ''"
                      >{{ $t('press_key_to_set') }}，<span class="text-red!">{{
                        $t('click_here_when_done')
                      }}</span></span
                    >
                  </div>
                  <div v-else>
                    <div v-if="item[1]">{{ item[1] }}</div>
                    <span v-else>{{ $t('no_shortcut_set') }}</span>
                  </div>
                </div>
              </div>
            </div>
            <div class="row">
              <label class="item-title"></label>
              <div class="wrapper">
                <BaseButton size="large" @click="resetShortcutKeyMap">{{ $t('restore_default') }}</BaseButton>
              </div>
            </div>
          </div>

          <!--          日志-->
          <Log v-if="tabIndex === 8" />

          <div v-if="tabIndex === 9" class="center flex-col">
            <About />
            <div class="text-md color-gray mt-10">Build {{ gitLastCommitHash }} {{ gitLastCommitTime }}</div>
          </div>
        </div>
      </div>
    </div>
  </BasePage>

  <BackupGateDialog v-model="showBackupGate">
    <template v-slot="{ disabled }">
      <BaseButton
        size="large"
        v-if="pendingNextAction === 'restore_history'"
        @click="restoreHistoryData"
        :disabled="disabled"
        :loading="restoreLoading"
      >
        {{ $t('restore_history_data') }}
      </BaseButton>

      <UploadButton
        @change="importData"
        :disabled="disabled"
        :loading="importLoading"
        accept="application/json,.zip,application/zip"
        v-else
      >
        {{ $t('import_data_restore') }}
      </UploadButton>
    </template>
  </BackupGateDialog>

  <Dialog v-model="showHistoryDialog" :title="$t('history_data_dialog_title')">
    <div class="p-4 w-120 max-w-[calc(100vw-2rem)] max-h-100 overflow-auto history-list">
      <div v-if="!historyBackups.length" class="color-gray">{{ $t('no_history_data') }}</div>
      <div v-else class="flex flex-col gap-3">
        <div>{{ $t('history_data_desc', { appName: APP_NAME }) }}</div>
        <div v-for="(item, i) in historyBackups" :key="item.key" class="history-item">
          <div>
            <div class="">{{ i + 1 }}{{ $t('index_version_label') }}{{ item.hash }}</div>
            <div class="color-gray">{{ $t('auto_backup_time') }}{{ formatHistoryTime(item.createdAt) }}</div>
          </div>
          <div class="mt-2">
            <BaseButton size="large" @click="openHistoryRestoreGate(item)" :disabled="restoreLoading">{{
              $t('restore_this_version')
            }}</BaseButton>
          </div>
        </div>
      </div>
    </div>
  </Dialog>
</template>

<style scoped lang="scss">
.account-box {
  width: 100%;
  max-width: 32rem;
  padding: 0.5rem 0;
}

.setting {
  min-height: min(46rem, calc(100dvh - 6rem));
  padding: 0;
  overflow: visible;
}

.setting-head {
  padding: 1.1rem 1.25rem 0.85rem;
  border-bottom: 1px solid var(--color-line);
  flex-shrink: 0;

  h1 {
    margin: 0;
  }
}

.mobile-setting-picker {
  display: none;
}

.account-fields {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  width: 100%;
  max-width: 26rem;
}
.data-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.75rem;
}
.danger-action {
  color: var(--color-red-strong);
}
.history-item {
  display: flex;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 0.75rem;
  padding: 0.75rem;
  border: 1px solid var(--color-line);
  border-radius: var(--radius-control);
  overflow-wrap: anywhere;
}

.setting-layout {
  display: flex;
  flex: 1;
  min-height: 0;
}

.setting .left {
  width: 14rem;
  box-sizing: border-box;
  flex-shrink: 0;
  border-right: 2px solid var(--color-line);
  padding: 0.75rem;
  overflow-y: auto;
  background: var(--bg-card-secend);

  .tabs {
    display: flex;
    flex-direction: column;
    gap: 0.25rem;

    .tab {
      position: relative;
      display: flex;
      align-items: center;
      width: 100%;
      min-height: 44px;
      box-sizing: border-box;
      border: none;
      background: transparent;
      text-align: left;
      gap: 0.65rem;
      padding: 0.6rem 0.75rem;
      border-radius: 0.75rem;
      cursor: pointer;
      font-family: var(--font-display);
      font-size: 0.88rem;
      font-weight: 700;
      color: var(--color-sub-text);
      transition:
        background 0.15s ease,
        color 0.15s ease;

      svg {
        width: 1.05rem;
        height: 1.05rem;
        flex-shrink: 0;
      }

      &:hover {
        background: var(--color-third);
        color: var(--color-main-text);
      }

      &.active {
        background: var(--color-accent-soft);
        color: var(--color-accent-strong);
        font-weight: 800;
      }

      .red-point {
        position: static;
        margin-left: auto;
      }
    }
  }
}

.setting .content {
  flex: 1;
  min-width: 0;
  overflow-wrap: anywhere;
  padding: 1rem 1.25rem 1.5rem;

  .row {
    min-height: 2.6rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 1.5rem;
    padding: 0.15rem 0;

    .wrapper {
      min-height: 2rem;
      flex: 1;
      display: flex;
      justify-content: flex-end;
      align-items: center;
      gap: var(--space);

      span {
        text-align: right;
        color: var(--color-sub-text);
      }

      .set-key {
        align-items: center;

        input {
          width: 9rem;
          box-sizing: border-box;
          margin-right: 0.6rem;
          height: 2rem;
          outline: none;
          font-size: 0.95rem;
          border: 2px solid var(--color-line);
          border-radius: 0.65rem;
          padding: 0 0.5rem;
          background: var(--color-input-bg);
          color: var(--color-main-text);
        }
      }
    }

    .main-title {
      font-size: 1.05rem;
      font-weight: 700;
    }

    .item-title {
      font-size: 0.95rem;
      font-weight: 500;
    }

    .sub-title {
      font-size: 0.85rem;
      color: var(--color-sub-text);
    }
  }

  .body {
    display: flex;
    flex-direction: column;
  }

  .scroll {
    flex: 1;
    padding-right: 0.4rem;
    overflow: auto;
  }

  .line {
    border-bottom: 1px solid var(--color-line);
  }
}

.history-list {
  max-width: calc(100vw - 2rem);
}

@media (max-width: 64rem) {
  .setting {
    height: auto;
    min-height: 0;
    padding: 0;
    overflow: visible;
    margin-bottom: 1rem;
  }

  .setting-head {
    padding: 0.95rem 0.9rem 0.7rem;
  }

  .setting-layout {
    flex-direction: column;
  }

  .setting .left {
    display: none;
  }

  .mobile-setting-picker {
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
    margin-top: 0.75rem;
    font-size: 0.85rem;
    font-weight: 600;

    select {
      width: 100%;
      min-width: 0;
      min-height: 44px;
      padding: 0.5rem 0.65rem;
      border: 2px solid var(--color-input-border);
      border-radius: var(--radius-control);
      background: var(--color-input-bg);
      color: var(--color-main-text);
      font: inherit;
    }
  }

  .data-actions {
    align-items: stretch;
  }
  .data-actions > * {
    flex: 1 1 auto;
  }
  .data-actions :deep(.base-button) {
    width: 100%;
  }

  .setting .content {
    overflow: visible;
    padding: 0.75rem 0.85rem 1.25rem;

    .row {
      flex-direction: column;
      align-items: flex-start;
      gap: 0.5rem;

      .wrapper {
        width: 100%;
        justify-content: flex-start;
        flex-wrap: wrap;

        span {
          text-align: left;
        }
      }
    }

    .body {
      height: auto;
      overflow: visible;

      .scroll {
        overflow: visible;
      }
    }
  }

  .account-box {
    max-width: 100%;
  }
}
</style>
