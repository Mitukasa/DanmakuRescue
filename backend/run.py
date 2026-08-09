"""
启动脚本 - python run.py 启动弹幕救场全部服务
"""

import sys
import os
import subprocess
import webbrowser
import time

# 确保项目根目录在 Python 路径中
_backend_dir = os.path.dirname(os.path.abspath(__file__))
_project_root = os.path.dirname(_backend_dir)
if _backend_dir not in sys.path:
    sys.path.insert(0, _backend_dir)

import uvicorn

from app.config import get_server_config, load_config


def start_frontend():
    """启动前端 Web 后台"""
    frontend_dir = os.path.join(_project_root, "frontend")
    if not os.path.exists(frontend_dir):
        print("  [跳过] 前端目录不存在")
        return None

    print("  [启动] 前端 Web 后台...")
    try:
        proc = subprocess.Popen(
            ["npx", "vite", "--config", "vite.admin.config.ts", "--port", "3000"],
            cwd=frontend_dir,
            creationflags=subprocess.CREATE_NEW_CONSOLE if os.name == "nt" else 0,
        )
        time.sleep(2)  # 等待启动
        return proc
    except Exception as e:
        print(f"  [失败] 前端启动失败: {e}")
        return None


def main():
    """启动全部服务"""
    try:
        cfg = load_config()
    except FileNotFoundError:
        print("[警告] 配置文件未找到，使用默认配置")
        cfg = {}

    server_cfg = cfg.get("server", {})
    host = server_cfg.get("host", "127.0.0.1")
    port = server_cfg.get("port", 8000)

    print("=" * 50)
    print("  弹幕救场 - 一键启动")
    print("=" * 50)

    # 启动前端
    frontend_proc = start_frontend()

    print()
    print("  服务地址:")
    print(f"    后端 API:   http://{host}:{port}")
    print(f"    前端后台:   http://{host}:3000")
    print(f"    WebSocket:  ws://{host}:{port}/ws")
    print(f"    API 文档:   http://{host}:{port}/docs")
    print("=" * 50)
    print()

    # 打开浏览器
    time.sleep(1)
    webbrowser.open(f"http://{host}:3000")

    # 启动后端
    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        reload=True,
        log_level="info",
        ws_max_size=16 * 1024 * 1024,
    )


if __name__ == "__main__":
    main()
