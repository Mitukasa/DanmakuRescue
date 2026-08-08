"""
Electron 悬浮窗进程管理服务
"""

from __future__ import annotations

import subprocess
import os
import logging

logger = logging.getLogger("electron_service")


class ElectronService:
    def __init__(self):
        self._process: subprocess.Popen | None = None
        self._frontend_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
            "frontend",
        )

    @property
    def is_running(self) -> bool:
        return self._process is not None and self._process.poll() is None

    async def start(self) -> dict:
        """启动 Electron 悬浮窗"""
        if self.is_running:
            return {"running": True, "pid": self._process.pid, "message": "悬浮窗已在运行"}

        try:
            # 先构建前端
            logger.info("正在构建前端...")
            subprocess.run(
                ["npx", "vite", "build"],
                cwd=self._frontend_dir,
                capture_output=True,
                timeout=60,
            )
            logger.info("前端构建完成，启动 Electron...")

            # 启动 Electron
            self._process = subprocess.Popen(
                ["npx", "electron", "."],
                cwd=self._frontend_dir,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            logger.info(f"Electron 已启动, PID={self._process.pid}")
            return {"running": True, "pid": self._process.pid, "message": "悬浮窗已启动"}
        except Exception as e:
            logger.error(f"启动 Electron 失败: {e}")
            self._process = None
            return {"running": False, "pid": None, "message": f"启动失败: {e}"}

    async def stop(self) -> dict:
        """停止 Electron 悬浮窗"""
        if not self.is_running:
            self._process = None
            return {"running": False, "pid": None, "message": "悬浮窗未在运行"}
        try:
            pid = self._process.pid
            self._process.terminate()
            self._process.wait(timeout=5)
            self._process = None
            logger.info(f"Electron 已停止, PID={pid}")
            return {"running": False, "pid": None, "message": "悬浮窗已停止"}
        except subprocess.TimeoutExpired:
            # 强制杀掉
            if self._process:
                self._process.kill()
                self._process.wait()
                self._process = None
            return {"running": False, "pid": None, "message": "已强制停止"}
        except Exception as e:
            if self._process:
                self._process.kill()
                self._process = None
            return {"running": False, "pid": None, "message": f"已强制停止: {e}"}

    def get_status(self) -> dict:
        running = self.is_running
        return {
            "running": running,
            "pid": self._process.pid if running else None,
        }


electron_service = ElectronService()
