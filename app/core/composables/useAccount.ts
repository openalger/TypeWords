import { ref } from 'vue'
import { Cloud } from '../utils/cloud'
import { useDataSyncPersistence } from './useDataSyncPersistence'

export function useAccount() {
  const dataSync = useDataSyncPersistence()
  const loading = ref(false)
  const syncLoading = ref(false)

  async function login(username: string, password: string): Promise<void> {
    loading.value = true
    try {
      await Cloud.login(username, password)
      await dataSync.syncAllAfterLogin()
    } finally {
      loading.value = false
    }
  }

  async function register(username: string, password: string): Promise<void> {
    loading.value = true
    try {
      await Cloud.register(username, password)
      await dataSync.syncAllAfterLogin()
    } finally {
      loading.value = false
    }
  }

  async function logout(): Promise<void> {
    loading.value = true
    try {
      await Cloud.logout()
      Cloud.setStatus('idle')
    } finally {
      loading.value = false
    }
  }

  async function syncNow(): Promise<boolean> {
    syncLoading.value = true
    try {
      return await dataSync.syncAllAfterLogin()
    } finally {
      syncLoading.value = false
    }
  }

  async function changePassword(oldPassword: string, newPassword: string): Promise<void> {
    loading.value = true
    try {
      await Cloud.changePassword(oldPassword, newPassword)
    } finally {
      loading.value = false
    }
  }

  return { loading, syncLoading, login, register, logout, syncNow, changePassword }
}
