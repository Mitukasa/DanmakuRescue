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
    x: 100,
    y: 100,
    transparent: true,  // 透明背景
    frame: true,  // 保留标题栏
    alwaysOnTop: true,
    skipTaskbar: false,
    resizable: true,
    hasShadow: false,
    minimizable: true,
    maximizable: false,
    fullscreenable: false,
    backgroundMaterial: 'acrylic',  // Windows 亚克力半透明效果
    backgroundColor: '#00000000',  // 完全透明
    webPreferences: {
      preload: join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
      backgroundThrottling: false,
    },
  })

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
