import { DanmakuList } from './components/DanmakuList'
import { ReplyPanel } from './components/ReplyPanel'
import { StatusBar } from './components/StatusBar'
import { WSClient } from './services/ws-client'
import type { ServerEvent, Danmaku, ReplyResult } from '@shared/types'

// ============ 初始化组件 ============
const danmakuList = new DanmakuList(
  document.getElementById('danmaku-list-container')!
)
const replyPanel = new ReplyPanel(
  document.getElementById('reply-panel-container')!
)
const statusBar = new StatusBar(
  document.getElementById('status-bar-container')!
)

// ============ WebSocket 客户端 ============
const wsClient = new WSClient('ws://127.0.0.1:8000/ws')

// 状态回调
wsClient.setStatusCallback((status, message) => {
  statusBar.updateStatus(status, message)
})

// 事件处理
wsClient.onEvent((event: ServerEvent) => {
  switch (event.type) {
    case 'danmaku':
      handleDanmaku(event.data)
      break
    case 'reply':
      handleReply(event.data)
      break
    case 'status':
      statusBar.updateStatus(event.data.status, event.data.message)
      break
  }
})

function handleDanmaku(data: Danmaku) {
  danmakuList.addDanmaku(data)
}

function handleReply(data: ReplyResult) {
  replyPanel.addReply(data)
}

// ============ 选择变化 → 启用/禁用生成按钮 ============
danmakuList.setSelectChangeCallback((ids) => {
  statusBar.setGenerateEnabled(ids.length > 0)
})

// ============ 按钮事件 ============
statusBar.onGenerate(async () => {
  const selectedDanmakus = danmakuList.getSelectedDanmaus()
  console.log('[生成回复] 选中的弹幕:', selectedDanmakus)
  if (selectedDanmakus.length === 0) return

  // 发送选中弹幕到后端生成回复
  try {
    const res = await fetch('http://127.0.0.1:8000/api/reply', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ danmaku_list: selectedDanmakus }),
    })
    const data = await res.json()
    console.log('[生成回复] 后端响应:', data)
    if (data.success && data.data) {
      // 直接从响应中显示回复
      for (const reply of data.data) {
        console.log('[生成回复] 添加回复:', reply)
        replyPanel.addReply(reply)
      }
      // 清除勾选状态
      danmakuList.clearSelection()
    }
  } catch (err) {
    console.error('[生成回复] 请求失败:', err)
  }
})

statusBar.onClear(() => {
  danmakuList.clearSelection()
  replyPanel.clearReplies()
  wsClient.sendClearSelection()
})

// ============ 窗口控制 ============
const electronAPI = (window as any).electronAPI

if (electronAPI) {
  document.getElementById('btn-minimize')?.addEventListener('click', () => {
    electronAPI.minimize()
  })

  document.getElementById('btn-close')?.addEventListener('click', () => {
    electronAPI.close()
  })
}

// ============ 启动连接 ============
wsClient.connect()

// 开发环境：注入模拟数据（方便调试）
if (import.meta.env.DEV) {
  setTimeout(() => {
    const mockDanmakus: Danmaku[] = [
      { id: '1', platform: 'bilibili', user_id: 'u1', username: '小明', content: '这个产品多少钱？', timestamp: Date.now(), type: 'chat' },
      { id: '2', platform: 'douyin', user_id: 'u2', username: '花花', content: '哈哈哈笑死了', timestamp: Date.now(), type: 'chat' },
      { id: '3', platform: 'bilibili', user_id: 'u3', username: '大白', content: '有红色的吗？', timestamp: Date.now(), type: 'chat' },
      { id: '4', platform: 'kuaishou', user_id: 'u4', username: '星辰', content: '主播好漂亮', timestamp: Date.now(), type: 'chat' },
      { id: '5', platform: 'bilibili', user_id: 'u5', username: '阿飞', content: '能便宜点吗？包邮不？', timestamp: Date.now(), type: 'chat' },
    ]
    mockDanmakus.forEach(d => danmakuList.addDanmaku(d))

    // 模拟回复
    setTimeout(() => {
      replyPanel.addReply({
        danmaku_id: '1',
        danmaku_content: '这个产品多少钱？',
        reply: '这款产品售价 199 元，现在下单有满减优惠，实际到手价只要 169 元哦！',
        intent: 'PRODUCT',
        source: 'rag',
      })
      replyPanel.addReply({
        danmaku_id: '3',
        danmaku_content: '有红色的吗？',
        reply: '有红色的，目前库存还有货，可以直接拍～红色款非常受欢迎！',
        intent: 'PRODUCT',
        source: 'search',
      })
    }, 800)
  }, 500)
}
