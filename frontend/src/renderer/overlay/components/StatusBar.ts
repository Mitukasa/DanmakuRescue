export class StatusBar {
  private container: HTMLElement
  private statusDot: HTMLElement
  private statusText: HTMLElement

  constructor(container: HTMLElement) {
    this.container = container
    this.render()
  }

  private render() {
    this.container.innerHTML = ''
    this.container.className = 'status-bar'

    // 左侧按钮区
    const leftActions = document.createElement('div')
    leftActions.className = 'status-actions'

    const generateBtn = document.createElement('button')
    generateBtn.className = 'btn btn-primary'
    generateBtn.id = 'btn-generate'
    generateBtn.innerHTML = '⚡ 生成回复'
    generateBtn.disabled = true

    const clearBtn = document.createElement('button')
    clearBtn.className = 'btn btn-secondary'
    clearBtn.id = 'btn-clear'
    clearBtn.innerHTML = '🗑 清除选择'

    leftActions.appendChild(generateBtn)
    leftActions.appendChild(clearBtn)

    // 右侧状态区
    const rightStatus = document.createElement('div')
    rightStatus.className = 'status-indicator'

    this.statusDot = document.createElement('span')
    this.statusDot.className = 'status-dot disconnected'

    this.statusText = document.createElement('span')
    this.statusText.className = 'status-text'
    this.statusText.textContent = '未连接'

    rightStatus.appendChild(this.statusDot)
    rightStatus.appendChild(this.statusText)

    this.container.appendChild(leftActions)
    this.container.appendChild(rightStatus)
  }

  updateStatus(status: string, message: string) {
    this.statusDot.className = 'status-dot ' + status
    this.statusText.textContent = message
  }

  setGenerateEnabled(enabled: boolean) {
    const btn = this.container.querySelector('#btn-generate') as HTMLButtonElement
    if (btn) btn.disabled = !enabled
  }

  onGenerate(callback: () => void) {
    const btn = this.container.querySelector('#btn-generate')
    btn?.addEventListener('click', callback)
  }

  onClear(callback: () => void) {
    const btn = this.container.querySelector('#btn-clear')
    btn?.addEventListener('click', callback)
  }
}
