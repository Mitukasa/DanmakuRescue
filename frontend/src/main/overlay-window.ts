import { BrowserWindow, screen, shell } from 'electron'
import { join } from 'path'

export function createOverlayWindow(): BrowserWindow {
  const { width: screenW, height: screenH } = screen.getPrimaryDisplay().workAreaSize

  const win = new BrowserWindow({
    width: Math.min(900, screenW - 100),
    height: Math.min(600, screenH - 100),
    x: screenW - Math.min(900, screenW - 100) - 30,
    y: 30,
    transparent: true,
    frame: false,
    alwaysOnTop: true,
    skipTaskbar: false,
    resizable: true,
    hasShadow: false,
    minimizable: true,
    maximizable: false,
    fullscreenable: false,
    backgroundMaterial: 'acrylic',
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
