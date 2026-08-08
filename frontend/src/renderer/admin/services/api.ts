import type { AppConfig, KnowledgeDoc, ReplyResult } from '../../../../../shared/types'

const API_BASE = 'http://127.0.0.1:8000/api'

// ============ 通用请求封装 ============
async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${url}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
  })
  if (!res.ok) {
    const msg = await res.text().catch(() => res.statusText)
    throw new Error(`请求失败 (${res.status}): ${msg}`)
  }
  return res.json()
}

// ============ 知识库 ============
export async function getKnowledgeDocs(): Promise<{ docs: KnowledgeDoc[] }> {
  const res = await request<{ success: boolean; data: any }>('/knowledge')
  return { docs: res.data || [] }
}

export function uploadDocument(file: File, onProgress?: (percent: number) => void): Promise<{ ok: boolean; doc?: KnowledgeDoc }> {
  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest()
    xhr.open('POST', `${API_BASE}/knowledge/upload`)

    xhr.upload.addEventListener('progress', (e) => {
      if (e.lengthComputable && onProgress) {
        onProgress(Math.round((e.loaded / e.total) * 100))
      }
    })

    xhr.addEventListener('load', () => {
      if (xhr.status >= 200 && xhr.status < 300) {
        try {
          resolve(JSON.parse(xhr.responseText))
        } catch {
          resolve({ ok: true })
        }
      } else {
        reject(new Error(`上传失败 (${xhr.status})`))
      }
    })

    xhr.addEventListener('error', () => reject(new Error('上传失败：网络错误')))
    xhr.addEventListener('abort', () => reject(new Error('上传已取消')))

    const formData = new FormData()
    formData.append('file', file)
    xhr.send(formData)
  })
}

export async function deleteDocument(id: string): Promise<{ ok: boolean }> {
  return request(`/knowledge/${id}`, { method: 'DELETE' })
}

// ============ 配置 ============
export async function getConfig(): Promise<AppConfig> {
  const res = await request<{ success: boolean; data: any }>('/config')
  return res.data as AppConfig
}

export async function saveConfig(section: string, config: Record<string, any>): Promise<any> {
  return request(`/config?section=${section}`, {
    method: 'PUT',
    body: JSON.stringify(config),
  })
}

// ============ LLM 模型列表 ============
export async function getLLMModels(): Promise<{ models: Array<{ id: string; name: string }> }> {
  const res = await request<{ success: boolean; data: any }>('/llm/models')
  // 后端返回 { success, data: [{id, name}...] }，转为前端需要的格式
  const list = res.data || []
  return { models: list }
}

// ============ 历史记录 ============
export async function getHistory(page: number = 1, pageSize: number = 20): Promise<{ items: ReplyResult[]; total: number }> {
  const res = await request<{ success: boolean; data: any }>(`/history?page=${page}&page_size=${pageSize}`)
  // 后端返回 { success, data: { items, total, page } }
  return {
    items: res.data?.items || [],
    total: res.data?.total || 0,
  }
}

// ============ Electron 悬浮窗控制 ============
export async function getElectronStatus(): Promise<{ running: boolean; pid: number | null }> {
  const res = await request<{ success: boolean; data: any }>('/electron/status')
  return res.data
}

export async function startElectron(): Promise<{ running: boolean; message: string }> {
  const res = await request<{ success: boolean; data: any; message: string }>('/electron/start', { method: 'POST' })
  return { running: res.data?.running ?? false, message: res.message }
}

export async function stopElectron(): Promise<{ running: boolean; message: string }> {
  const res = await request<{ success: boolean; data: any; message: string }>('/electron/stop', { method: 'POST' })
  return { running: res.data?.running ?? false, message: res.message }
}

// ============ 测试连接 ============
export async function testBilibili(roomId: number): Promise<{ success: boolean; message: string }> {
  const res = await request<{ success: boolean; data: any; message: string }>(
    `/danmaku/test/bilibili?room_id=${roomId}`,
    { method: 'POST' }
  )
  return { success: res.success, message: res.message }
}

export async function testDouyin(liveId: string): Promise<{ success: boolean; message: string }> {
  const res = await request<{ success: boolean; data: any; message: string }>(
    `/danmaku/test/douyin?live_id=${liveId}`,
    { method: 'POST' }
  )
  return { success: res.success, message: res.message }
}
