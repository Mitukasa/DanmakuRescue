"""
WebSocket 路由 - 处理前端 WebSocket 连接
"""

from __future__ import annotations

import json
import logging

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.core.ws_manager import ws_manager
from app.services.danmaku_service import danmaku_service
from app.models.schemas import Danmaku

logger = logging.getLogger("danmaku_rescue.routers.ws")

router = APIRouter()


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket 端点。

    客户端连接后：
    - 接收服务端推送的弹幕（type: danmaku）
    - 接收服务端推送的回复（type: reply）
    - 接收状态消息（type: status）

    客户端可发送：
    - select_danmaku: 选中的弹幕 ID 列表
    - clear_selection: 清空选择
    - config_update: 配置更新
    """
    await ws_manager.connect(websocket)
    await ws_manager.broadcast_status("connected", "客户端已连接")

    try:
        while True:
            data = await websocket.receive_text()
            try:
                event = json.loads(data)
            except json.JSONDecodeError:
                logger.warning(f"收到无效的 JSON: {data[:100]}")
                continue

            event_type = event.get("type", "")
            event_data = event.get("data", {})

            await _handle_client_event(websocket, event_type, event_data)

    except WebSocketDisconnect:
        await ws_manager.disconnect(websocket)
        await ws_manager.broadcast_status("disconnected", "客户端已断开")
    except Exception as e:
        logger.error(f"WebSocket 异常: {e}")
        await ws_manager.disconnect(websocket)


async def _handle_client_event(websocket: WebSocket, event_type: str, data: dict) -> None:
    """处理客户端发送的事件"""

    if event_type == "select_danmaku":
        danmaku_ids = data.get("danmaku_ids", [])
        logger.info(f"客户端选中弹幕: {danmaku_ids}")
        # 回复生成由 /api/reply 接口处理，这里只是记录

    elif event_type == "clear_selection":
        logger.info("客户端清空选择")

    elif event_type == "config_update":
        logger.info(f"客户端请求更新配置: {list(data.keys())}")
        # 配置更新通过 /api/config 接口处理

    else:
        logger.debug(f"未知的客户端事件: {event_type}")


# === 弹幕回调注册 ===

async def _on_danmaku(danmaku: Danmaku) -> None:
    """弹幕到达时的回调 → 广播给所有 WebSocket 客户端"""
    await ws_manager.broadcast_danmaku(danmaku.model_dump())


def register_danmaku_callback() -> None:
    """注册弹幕回调，使弹幕自动推送到前端"""
    danmaku_service.set_callback(_on_danmaku)
    logger.info("已注册弹幕回调 → WebSocket 广播")
