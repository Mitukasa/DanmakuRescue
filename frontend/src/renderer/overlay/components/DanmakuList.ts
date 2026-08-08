import type { Danmaku } from '@shared/types'

export class DanmakuList {
  private container: HTMLElement
  private listEl: HTMLElement
  private selectedIds: Set<string> = new Set()
  private danmakus: Danmaku[] = []
  private onSelectChange?: (ids: string[]) => void

  constructor(container: HTMLElement) {
    this.container = container
    this.render()
  }

  setSelectChangeCallback(cb: (ids: string[]) => void) {
    this.onSelectChange = cb
  }

  private render() {
    this.container.innerHTML = ''
    this.container.className = 'danmaku-list'

    // 标题栏
    const header = document.createElement('div')
    header.className = 'panel-header'
    header.innerHTML = '弹幕列表'
    this.container.appendChild(header)

    // 列表容器
    this.listEl = document.createElement('div')
    this.listEl.className = 'danmaku-items'
    this.container.appendChild(this.listEl)

    this.updateList()
  }

  addDanmaku(danmaku: Danmaku) {
    // 去重
    if (this.danmakus.some(d => d.id === danmaku.id)) return

    // 新弹幕插入顶部
    this.danmakus.unshift(danmaku)

    // 限制最多100条
    if (this.danmakus.length > 100) {
      this.danmakus.pop()
    }

    this.insertItem(danmaku)
  }

  private insertItem(danmaku: Danmaku) {
    const item = document.createElement('div')
    item.className = 'danmaku-item'
    item.dataset.id = danmaku.id

    const checkbox = document.createElement('input')
    checkbox.type = 'checkbox'
    checkbox.className = 'danmaku-checkbox'
    checkbox.checked = this.selectedIds.has(danmaku.id)

    // 切换选中状态的函数
    const toggleSelect = () => {
      const isChecked = !checkbox.checked
      checkbox.checked = isChecked
      if (isChecked) {
        this.selectedIds.add(danmaku.id)
      } else {
        this.selectedIds.delete(danmaku.id)
      }
      item.classList.toggle('selected', isChecked)
      this.onSelectChange?.(Array.from(this.selectedIds))
    }

    checkbox.addEventListener('change', toggleSelect)
    // 点击整行也能勾选
    item.addEventListener('click', (e) => {
      // 避免重复触发（如果点击的是 checkbox 本身）
      if (e.target !== checkbox) {
        toggleSelect()
      }
    })

    const content = document.createElement('div')
    content.className = 'danmaku-content'

    const username = document.createElement('span')
    username.className = 'danmaku-username'
    username.textContent = danmaku.username

    const text = document.createElement('span')
    text.className = 'danmaku-text'
    text.textContent = danmaku.content

    const platform = document.createElement('span')
    platform.className = 'danmaku-platform'
    platform.textContent = this.getPlatformIcon(danmaku.platform)

    content.appendChild(username)
    content.appendChild(text)
    content.appendChild(platform)

    item.appendChild(checkbox)
    item.appendChild(content)

    // 插入到列表顶部
    if (this.listEl.firstChild) {
      this.listEl.insertBefore(item, this.listEl.firstChild)
    } else {
      this.listEl.appendChild(item)
    }

    // 入场动画
    requestAnimationFrame(() => item.classList.add('enter'))
  }

  private updateList() {
    this.listEl.innerHTML = ''
    for (const d of this.danmakus) {
      this.insertItem(d)
    }
  }

  getSelectedIds(): string[] {
    return Array.from(this.selectedIds)
  }

  getSelectedDanmaus(): Danmaku[] {
    return this.danmakus.filter(d => this.selectedIds.has(d.id))
  }

  clearSelection() {
    this.selectedIds.clear()
    this.listEl.querySelectorAll('.danmaku-item').forEach(el => {
      el.classList.remove('selected')
      const cb = el.querySelector('input[type=checkbox]') as HTMLInputElement
      if (cb) cb.checked = false
    })
    this.onSelectChange?.([])
  }

  private getPlatformIcon(platform: string): string {
    const icons: Record<string, string> = {
      bilibili: 'B',
      douyin: '抖',
      kuaishou: '快',
      huya: '虎',
      douyu: '斗',
      wechat: '微',
    }
    return icons[platform] || ''
  }
}
