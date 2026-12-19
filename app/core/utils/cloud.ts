import { reactive } from 'vue'
import { get, set } from 'idb-keyval'
import { LOCAL_FILE_KEY } from '../config/env'
import { useRuntimeStore } from '../stores'

const TOKEN_KEY = 'tw_account_token'
const USER_KEY = 'tw_account_user'
const API_BASE = '/api'

export interface CloudUser {
  id: number
  username: string
}

export type CloudStatus = 'idle' | 'syncing' | 'success' | 'error'

export interface CloudFileInfo {
  id: string
  size: number
  mime?: string
  updated_at?: string
}

export interface CloudDataMetaRow {
  type: string
  updated_at?: string
  data_version?: number
}

export interface CloudDataRow extends CloudDataMetaRow {
  data: unknown
}

interface AuthResponse {
  token: string
  user: CloudUser
  expires_at?: string
}

export class CloudApiError extends Error {
  status: number
  code?: string

  constructor(status: number, message: string, code?: string) {
    super(message)
    this.name = 'CloudApiError'
    this.status = status
    this.code = code
  }
}

export const cloudState = reactive({
  user: null as CloudUser | null,
  status: 'idle' as CloudStatus,
  statusMessage: '',
  hydrated: false,
})

function storageAvailable(): boolean {
  return typeof localStorage !== 'undefined'
}

function readStoredUser(): CloudUser | null {
  if (!storageAvailable()) return null
  try {
    const raw = localStorage.getItem(USER_KEY)
    if (!raw) return null
    const user = JSON.parse(raw) as CloudUser
    return user && typeof user.id === 'number' && typeof user.username === 'string' ? user : null
  } catch {
    return null
  }
}

export function hydrateCloudState(): void {
  if (!storageAvailable()) return
  cloudState.user = readStoredUser()
  cloudState.hydrated = true
}

function getToken(): string | null {
  if (!storageAvailable()) return null
  return localStorage.getItem(TOKEN_KEY)
}

function setAuth(token: string, user: CloudUser): void {
  if (storageAvailable()) {
    localStorage.setItem(TOKEN_KEY, token)
    localStorage.setItem(USER_KEY, JSON.stringify(user))
  }
  cloudState.user = user
  cloudState.hydrated = true
}

function clearAuth(): void {
  if (storageAvailable()) {
    localStorage.removeItem(TOKEN_KEY)
    localStorage.removeItem(USER_KEY)
  }
  cloudState.user = null
  cloudState.hydrated = true
}

async function request<T>(path: string, init: RequestInit = {}, withAuth = true): Promise<T> {
  const headers = new Headers(init.headers)
  if (withAuth) {
    const token = getToken()
    if (!token) throw new CloudApiError(401, '请先登录', 'unauthorized')
    headers.set('Authorization', `Bearer ${token}`)
  }
  if (typeof init.body === 'string' && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json')
  }

  let res: Response
  try {
    res = await fetch(`${API_BASE}${path}`, { ...init, headers })
  } catch {
    throw new CloudApiError(0, '网络连接失败，请检查网络后重试', 'network_error')
  }

  if (!res.ok) {
    let code: string | undefined
    let message = ''
    try {
      const data = await res.json()
      code = data?.error
      message = data?.message || ''
    } catch {
      // ignore non-json error body
    }
    if (res.status === 401 && withAuth) {
      clearAuth()
      message = message || '登录已过期，请重新登录'
    }
    throw new CloudApiError(res.status, message || `请求失败 (${res.status})`, code)
  }

  const contentType = res.headers.get('content-type') || ''
  if (contentType.includes('application/json')) {
    return (await res.json()) as T
  }
  return (await res.blob()) as unknown as T
}

export class Cloud {
  static isLoggedIn(): boolean {
    if (!cloudState.hydrated) hydrateCloudState()
    return !!getToken() && !!cloudState.user
  }

  /** 是否允许同步：已登录且持有 token */
  static check(): boolean {
    return !!getToken()
  }

  static getUser(): CloudUser | null {
    if (!cloudState.hydrated) hydrateCloudState()
    return cloudState.user
  }

  static async register(username: string, password: string): Promise<CloudUser> {
    const res = await request<AuthResponse>(
      '/auth/register',
      { method: 'POST', body: JSON.stringify({ username, password }) },
      false
    )
    setAuth(res.token, res.user)
    return res.user
  }

  static async login(username: string, password: string): Promise<CloudUser> {
    const res = await request<AuthResponse>(
      '/auth/login',
      { method: 'POST', body: JSON.stringify({ username, password }) },
      false
    )
    setAuth(res.token, res.user)
    return res.user
  }

  static async logout(): Promise<void> {
    try {
      if (getToken()) {
        await request('/auth/logout', { method: 'POST' })
      }
    } catch {
      // token may already be expired; always clear local auth state
    } finally {
      clearAuth()
    }
  }

  static async refreshUser(): Promise<CloudUser | null> {
    if (!getToken()) return null
    const res = await request<{ user: CloudUser }>('/auth/me')
    setAuth(getToken() as string, res.user)
    return res.user
  }

  static async changePassword(oldPassword: string, newPassword: string): Promise<CloudUser> {
    const res = await request<AuthResponse>('/auth/password', {
      method: 'POST',
      body: JSON.stringify({ old_password: oldPassword, new_password: newPassword }),
    })
    setAuth(res.token, res.user)
    return res.user
  }

  static async getMeta(types: string[]): Promise<CloudDataMetaRow[]> {
    if (!types.length) return []
    const res = await request<{ rows: CloudDataMetaRow[] }>(
      `/data/meta?types=${encodeURIComponent(types.join(','))}`
    )
    return res.rows ?? []
  }

  static async getRows(types: string[]): Promise<CloudDataRow[]> {
    if (!types.length) return []
    const res = await request<{ rows: CloudDataRow[] }>(`/data/rows?types=${encodeURIComponent(types.join(','))}`)
    return res.rows ?? []
  }

  static async upsertRows(rows: CloudDataRow[]): Promise<void> {
    await request('/data', { method: 'POST', body: JSON.stringify({ rows }) })
  }

  static async listFiles(): Promise<CloudFileInfo[]> {
    const res = await request<{ files: CloudFileInfo[] }>('/files')
    return res.files ?? []
  }

  static async uploadFile(id: string, blob: Blob): Promise<void> {
    await request(`/files/${encodeURIComponent(id)}`, {
      method: 'PUT',
      body: blob,
      headers: { 'Content-Type': blob.type || 'application/octet-stream' },
    })
  }

  static async downloadFile(id: string): Promise<Blob> {
    return await request<Blob>(`/files/${encodeURIComponent(id)}`)
  }

  static async deleteFile(id: string): Promise<void> {
    await request(`/files/${encodeURIComponent(id)}`, { method: 'DELETE' })
  }

  static async deleteAllFiles(): Promise<void> {
    await request('/files', { method: 'DELETE' })
  }

  static getStatus(): { status: CloudStatus; statusMessage?: string } {
    return {
      status: cloudState.status,
      statusMessage: cloudState.statusMessage || undefined,
    }
  }

  static setStatus(status: CloudStatus, statusMessage?: string): void {
    cloudState.status = status
    cloudState.statusMessage = statusMessage ?? ''
    try {
      const runtimeStore = useRuntimeStore()
      runtimeStore.isError = status === 'error'
    } catch {
      // pinia may not be active during early boot
    }
    if (status === 'error' && typeof window !== 'undefined') {
      window.umami?.track?.('sp-error', { error: statusMessage })
    }
  }
}

type LocalAudioRecord = { id: string; file: Blob }

/** 将本地 IndexedDB 中的自定义音频上传到服务器（按 id/size 跳过已存在文件）。 */
export async function syncLocalFilesToServer(onlyIds?: string[]): Promise<void> {
  if (!Cloud.check()) return
  const records = (((await get(LOCAL_FILE_KEY)) as LocalAudioRecord[] | undefined) ?? []).filter(Boolean)
  const targets = onlyIds?.length ? records.filter(rec => onlyIds.includes(rec.id)) : records
  if (!targets.length) return

  const remote = await Cloud.listFiles()
  const remoteMap = new Map(remote.map(item => [item.id, item]))
  for (const rec of targets) {
    if (!rec?.id || !rec.file) continue
    const existing = remoteMap.get(rec.id)
    if (existing && Number(existing.size) === rec.file.size) continue
    await Cloud.uploadFile(rec.id, rec.file)
  }
}

/** 双向同步自定义音频：拉取服务器缺失文件，上传本地缺失文件（只请求一次文件列表）。 */
export async function syncAllFiles(): Promise<void> {
  if (!Cloud.check()) return
  const remote = await Cloud.listFiles()
  const remoteMap = new Map(remote.map(item => [item.id, item]))
  const local = (((await get(LOCAL_FILE_KEY)) as LocalAudioRecord[] | undefined) ?? []).filter(Boolean)
  const localMap = new Map(local.map(rec => [rec.id, rec]))
  let changed = false

  for (const item of remote) {
    const existing = localMap.get(item.id)
    if (existing?.file && Number(existing.file.size) === Number(item.size)) continue
    const blob = await Cloud.downloadFile(item.id)
    const next = { id: item.id, file: blob }
    const index = local.findIndex(rec => rec.id === item.id)
    if (index >= 0) {
      local[index] = next
    } else {
      local.push(next)
    }
    localMap.set(item.id, next)
    changed = true
  }
  if (changed) {
    await set(LOCAL_FILE_KEY, local)
  }

  for (const rec of local) {
    if (!rec?.id || !rec.file) continue
    const existing = remoteMap.get(rec.id)
    if (existing && Number(existing.size) === rec.file.size) continue
    await Cloud.uploadFile(rec.id, rec.file)
  }
}
