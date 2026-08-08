import { BrowserWindow, screen, shell } from 'electron'
import { join, dirname } from 'path'
import { fileURLToPath } from 'url'

// ESM 兼容的 __dirname
const __filename = fileURLToPath(import.meta.url)
const __dirname = dirname(__filename)

export function createOverlayWindow(): BrowserWindow {
  const { width: screenW, height: screenH } = screen.getPrimaryDisplay().workAreaSize

  const win = new BrowserWindow({
    width: Math.min(900, screenW - 100),
    height: Math.min(600, screenH - 100),
    x: 100,  // 改到左边，更容易看到
    y: 100,
    transparent: false,  // 先关闭透明，测试能否看到窗口
    frame: true,  // 先显示边框，确认窗口存在
    alwaysOnTop: true,
    skipTaskbar: false,
    resizable: true,
    hasShadow: true,
    minimizable: true,
    maximizable: false,
    fullscreenable: false,
    backgroundColor: '#1a1a2e',  // 深色背景
    webPreferences: {
      preload: join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
      backgroundThrottling: false,
    },
  })

  // 亚克力效果备用配置
  win.setBackgroundColor('#00000000')

  // 加载页面
  if (process.env.VITE_DEV_SERVER_URL) {
    win.loadURL(process.env.VITE_DEV_SERVER_URL + 'src/renderer/overlay/index.html')
  } else {
    win.loadFile(join(__dirname, '../src/renderer/overlay/index.html'))
  }

  // 窗口内链接用系统浏览器打开
  win.webContents.setWindowOpenHandler(({ url }) => {
    shell.openExternal(url)
    return { action: 'deny' }
  })

  return win
}
