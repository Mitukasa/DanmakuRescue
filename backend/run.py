"""
启动脚本 - python run.py 启动DanmakuRescue后端服务
"""

import sys
import os
import webbrowser

# 确保项目根目录在 Python 路径中
_backend_dir = os.path.dirname(os.path.abspath(__file__))
_project_root = os.path.dirname(_backend_dir)
if _backend_dir not in sys.path:
    sys.path.insert(0, _backend_dir)

import uvicorn

from app.config import get_server_config, load_config


def main():
    """启动后端服务"""
    try:
        cfg = load_config()
    except FileNotFoundError:
        print("[警告] 配置文件未找到，使用默认配置")
        cfg = {}

    server_cfg = cfg.get("server", {})
    host = server_cfg.get("host", "127.0.0.1")
    port = server_cfg.get("port", 8000)

    print("=" * 50)
    print("  DanmakuRescue - 后端启动")
    print("=" * 50)
    print(f"  后端 API:   http://{host}:{port}")
    print(f"  WebSocket:  ws://{host}:{port}/ws")
    print(f"  API 文档:   http://{host}:{port}/docs")
    print()
    print("  前端需要单独启动：")
    print(f"  cd {_project_root}\\frontend")
    print("  npx vite --config vite.admin.config.ts --port 3000")
    print("=" * 50)
    print()

    # 打开 API 文档
    webbrowser.open(f"http://{host}:{port}/docs")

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
