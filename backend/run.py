"""
启动脚本 - python run.py 启动弹幕救场后端服务
"""

import sys
import os

# 确保项目根目录在 Python 路径中
_backend_dir = os.path.dirname(os.path.abspath(__file__))
if _backend_dir not in sys.path:
    sys.path.insert(0, _backend_dir)

import uvicorn

from app.config import get_server_config, load_config


def main():
    """启动服务"""
    try:
        cfg = load_config()
    except FileNotFoundError:
        print("[警告] 配置文件未找到，使用默认配置")
        cfg = {}

    server_cfg = cfg.get("server", {})
    host = server_cfg.get("host", "127.0.0.1")
    port = server_cfg.get("port", 8000)

    print("=" * 50)
    print("  弹幕救场后端 - Danmaku Rescue Backend")
    print("=" * 50)
    print(f"  地址: http://{host}:{port}")
    print(f"  WebSocket: ws://{host}:{port}/ws")
    print(f"  API 文档: http://{host}:{port}/docs")
    print("=" * 50)

    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        reload=True,  # 开发模式：文件变化自动重启
        log_level="info",
        ws_max_size=16 * 1024 * 1024,  # WebSocket 最大消息 16MB
    )


if __name__ == "__main__":
    main()
