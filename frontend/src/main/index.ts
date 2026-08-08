import { app, BrowserWindow, ipcMain } from 'electron'
import { createOverlayWindow } from './overlay-window'

let overlayWindow: BrowserWindow | null = null

app.whenReady().then(() => {
  overlayWindow = createOverlayWindow()

  // ============ IPC 窗口控制 ============
  ipcMain.on('window:minimize', () => {
    overlayWindow?.minimize()
  })

  ipcMain.on('window:close', () => {
    overlayWindow?.close()
  })

  ipcMain.on('window:toggle-maximize', () => {
    const win = overlayWindow
    if (!win) return
    if (win.isMaximized()) {
      win.unmaximize()
    } else {
      win.maximize()
    }
  })

  ipcMain.on('window:start-drag', () => {
    const win = overlayWindow
    if (win && !win.isMaximized()) {
      win.move()
    }
  })

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      overlayWindow = createOverlayWindow()
    }
  })
})

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit()
  }
})
