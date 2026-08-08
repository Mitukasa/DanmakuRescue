import type { ServerEvent, ClientEvent, Danmaku, ReplyResult } from '@shared/types'

type EventHandler = (event: ServerEvent) => void

export class WSClient {
  private ws: WebSocket | null = null
  private url: string
  private reconnectTimer: number | null = null
  private handlers: Set<EventHandler> = new Set()
  private _status: 'connecting' | 'connected' | 'disconnected' = 'disconnected'
  private onStatusChange?: (status: string, message: string) => void

  constructor(url: string = 'ws://127.0.0.1:8765/ws') {
    this.url = url
  }

  get status() {
    return this._status
  }

  setStatusCallback(cb: (status: string, message: string) => void) {
    this.onStatusChange = cb
  }

  connect() {
    if (this.ws?.readyState === WebSocket.OPEN) return

    this._status = 'connecting'
    this.notifyStatus('connecting', '正在连接...')

    try {
      this.ws = new WebSocket(this.url)
    } catch {
      this.scheduleReconnect()
      return
    }

    this.ws.onopen = () => {
      this._status = 'connected'
      this.notifyStatus('connected', '已连接')
      if (this.reconnectTimer) {
        clearTimeout(this.reconnectTimer)
        this.reconnectTimer = null
      }
    }

    this.ws.onmessage = (event) => {
      try {
        const data: ServerEvent = JSON.parse(event.data)
        this.handlers.forEach(handler => handler(data))
      } catch (e) {
        console.error('[WS] 消息解析失败:', e)
      }
    }

    this.ws.onclose = () => {
      this._status = 'disconnected'
      this.notifyStatus('disconnected', '连接断开，3秒后重连...')
      this.scheduleReconnect()
    }

    this.ws.onerror = () => {
      this._status = 'disconnected'
      this.notifyStatus('disconnected', '连接错误')
    }
  }

  private scheduleReconnect() {
    if (this.reconnectTimer) return
    this.reconnectTimer = window.setTimeout(() => {
      this.reconnectTimer = null
      this.connect()
    }, 3000)
  }

  disconnect() {
    if (this.reconnectTimer) {
      clearTimeout(this.reconnectTimer)
      this.reconnectTimer = null
    }
    this.ws?.close()
    this.ws = null
    this._status = 'disconnected'
  }

  onEvent(handler: EventHandler) {
    this.handlers.add(handler)
    return () => this.handlers.delete(handler)
  }

  send(event: ClientEvent) {
    if (this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(event))
    }
  }

  sendSelectDanmaku(ids: string[]) {
    this.send({ type: 'select_danmaku', data: { danmaku_ids: ids } })
  }

  sendClearSelection() {
    this.send({ type: 'clear_selection' })
  }

  private notifyStatus(status: string, message: string) {
    this.onStatusChange?.(status, message)
    this.handlers.forEach(h => h({
      type: 'status',
      data: { status, message }
    }))
  }
}
