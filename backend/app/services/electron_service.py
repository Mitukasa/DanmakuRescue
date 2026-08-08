"""
Electron 悬浮窗进程管理服务
"""

from __future__ import annotations

import subprocess
import os
import sys
import logging

logger = logging.getLogger("electron_service")


def _is_windows() -> bool:
    return sys.platform == "win32"


def _cmd(cmd: str) -> str:
    """Windows 上 npx/node 需要 .cmd 后缀"""
    if _is_windows():
        return f"{cmd}.cmd"
    return cmd


class ElectronService:
    def __init__(self):
        self._process: subprocess.Popen | None = None
        # 从 backend/app/services/ 往上 3 级到项目根目录，然后找 frontend
        backend_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        project_root = os.path.dirname(backend_dir)
        self._frontend_dir = os.path.join(project_root, "frontend")

    @property
    def is_running(self) -> bool:
        return self._process is not None and self._process.poll() is None

    async def start(self) -> dict:
        """启动 Electron 悬浮窗"""
        if self.is_running:
            return {"running": True, "pid": self._process.pid, "message": "悬浮窗已在运行"}

        try:
            # 先构建前端
            logger.info(f"正在构建前端: {self._frontend_dir}")
            build_result = subprocess.run(
                f"{_cmd('npx')} vite build" if _is_windows() else ["npx", "vite", "build"],
                cwd=self._frontend_dir,
                capture_output=True,
                text=True,
                timeout=120,
                shell=_is_windows(),
            )
            if build_result.returncode != 0:
                logger.error(f"前端构建失败: {build_result.stderr}")
                return {"running": False, "pid": None, "message": f"前端构建失败: {build_result.stderr[:200]}"}
            logger.info("前端构建完成，启动 Electron...")

            # 直接调 electron 可执行文件（更可靠）
            electron_bin = os.path.join(self._frontend_dir, "node_modules", ".bin", "electron.cmd" if _is_windows() else "electron")
            if not os.path.exists(electron_bin):
                # 回退：用 npx
                logger.info("electron 二进制未找到，使用 npx")
                self._process = subprocess.Popen(
                    f"{_cmd('npx')} electron ." if _is_windows() else ["npx", "electron", "."],
                    cwd=self._frontend_dir,
                    shell=_is_windows(),
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                )
            else:
                self._process = subprocess.Popen(
                    [electron_bin, "."],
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
