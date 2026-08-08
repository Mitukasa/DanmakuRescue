import type { ReplyResult } from '@shared/types'

interface ReplyEntry {
  result: ReplyResult
  displayedText: string
  fullText: string
}

export class ReplyPanel {
  private container: HTMLElement
  private listEl: HTMLElement
  private entries: ReplyEntry[] = []
  private typingTimers: Map<string, number> = new Map()

  constructor(container: HTMLElement) {
    this.container = container
    this.render()
  }

  private render() {
    this.container.innerHTML = ''
    this.container.className = 'reply-panel'

    const header = document.createElement('div')
    header.className = 'panel-header'
    header.innerHTML = '<span class="panel-icon">🤖</span> 回复面板'
    this.container.appendChild(header)

    this.listEl = document.createElement('div')
    this.listEl.className = 'reply-items'
    this.container.appendChild(this.listEl)
  }

  addReply(result: ReplyResult) {
    // 清除已有的同弹幕回复
    this.removeReply(result.danmaku_id)

    const entry: ReplyEntry = {
      result,
      displayedText: '',
      fullText: result.reply,
    }
    this.entries.push(entry)
    this.renderEntry(entry)
    this.startTypewriter(entry)
  }

  private removeReply(danmakuId: string) {
    // 清除打字机定时器
    const timer = this.typingTimers.get(danmakuId)
    if (timer) {
      clearTimeout(timer)
      this.typingTimers.delete(danmakuId)
    }

    // 移除DOM
    const el = this.listEl.querySelector(`[data-danmaku-id="${danmakuId}"]`)
    if (el) el.remove()

    this.entries = this.entries.filter(e => e.danmaku_id !== danmakuId)
  }

  private renderEntry(entry: ReplyEntry) {
    const item = document.createElement('div')
    item.className = 'reply-item'
    item.dataset.danmakuId = entry.result.danmaku_id

    // 弹幕原文引用
    const quote = document.createElement('div')
    quote.className = 'reply-quote'
    quote.textContent = `「${entry.result.danmaku_content}」`

    // 回复内容
    const replyContent = document.createElement('div')
    replyContent.className = 'reply-content'
    replyContent.dataset.danmakuId = entry.result.danmaku_id
    replyContent.innerHTML = '<span class="reply-cursor">▋</span>'

    // 来源标签
    const sourceTag = document.createElement('span')
    sourceTag.className = `reply-source reply-source-${entry.result.source}`
    const sourceLabels: Record<string, string> = {
      rag: '📚 RAG',
      search: '🔍 搜索',
      llm: '🧠 LLM',
    }
    sourceTag.textContent = sourceLabels[entry.result.source] || entry.result.source

    item.appendChild(quote)
    item.appendChild(replyContent)
    item.appendChild(sourceTag)

    this.listEl.appendChild(item)

    // 入场动画
    requestAnimationFrame(() => item.classList.add('enter'))
  }

  private startTypewriter(entry: ReplyEntry) {
    const contentEl = this.listEl.querySelector(
      `.reply-content[data-danmaku-id="${entry.result.danmaku_id}"]`
    )
    if (!contentEl) return

    const chars = Array.from(entry.fullText)
    let index = 0
    const speed = 30 // 每字30ms

    const tick = () => {
      if (index >= chars.length) {
        // 完成，移除光标
        contentEl.innerHTML = entry.fullText
        this.typingTimers.delete(entry.result.danmaku_id)
        return
      }

      entry.displayedText += chars[index]
      contentEl.innerHTML = entry.displayedText + '<span class="reply-cursor">▋</span>'
      index++

      const timer = window.setTimeout(tick, speed)
      this.typingTimers.set(entry.result.danmaku_id, timer)
    }

    tick()
  }

  clearReplies() {
    // 清除所有打字机定时器
    for (const timer of this.typingTimers.values()) {
      clearTimeout(timer)
    }
    this.typingTimers.clear()
    this.entries = []
    this.listEl.innerHTML = ''
  }
}
