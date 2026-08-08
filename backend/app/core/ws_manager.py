"""
WebSocket 连接管理器
参考 subtitle_server.py 的 SubtitleServer 广播架构
"""

from __future__ import annotations

import asyncio
import json
import logging
from typing import Any

from fastapi import WebSocket
from starlette.websockets import WebSocketState

logger = logging.getLogger("danmaku_rescue.ws_manager")


class WebSocketManager:
    """
    管理所有 WebSocket 客户端连接，支持广播消息。

    功能：
    - 管理多个客户端连接（前端页面）
    - 广播消息给所有已连接客户端
    - 自动清理断开连接
    - 支持心跳保活
    """

    def __init__(self):
        # 活跃连接集合
        self._connections: set[WebSocket] = set()
        # 连接锁，防止并发修改
        self._lock = asyncio.Lock()
        # 最后一条广播消息（新连接时发送）
        self._last_message: dict[str, Any] | None = None
        logger.info("WebSocketManager 已初始化")

    @property
    def client_count(self) -> int:
        """当前连接数"""
        return len(self._connections)

    async def connect(self, websocket: WebSocket) -> None:
        """接受并注册一个新的 WebSocket 连接"""
        await websocket.accept()
        async with self._lock:
            self._connections.add(websocket)
        logger.info(f"客户端已连接，当前连接数: {self.client_count}")

        # 如果有最后一条消息，立即发给新连接
        if self._last_message:
            try:
                await websocket.send_json(self._last_message)
            except Exception as e:
                logger.warning(f"发送历史消息失败: {e}")

    async def disconnect(self, websocket: WebSocket) -> None:
        """移除一个断开的连接"""
        async with self._lock:
            self._connections.discard(websocket)
        logger.info(f"客户端已断开，当前连接数: {self.client_count}")

    async def broadcast(self, message: dict[str, Any]) -> None:
        """
        广播消息给所有已连接的客户端。
        自动清理失败连接。
        """
        self._last_message = message
        payload = json.dumps(message, ensure_ascii=False)

        dead_connections: list[WebSocket] = []

        async with self._lock:
            connections = list(self._connections)

        for ws in connections:
            try:
                if ws.client_state == WebSocketState.CONNECTED:
                    await ws.send_text(payload)
                else:
                    dead_connections.append(ws)
            except Exception as e:
                logger.warning(f"广播消息失败: {e}")
                dead_connections.append(ws)

        # 清理死连接
        if dead_connections:
            async with self._lock:
                for ws in dead_connections:
                    self._connections.discard(ws)
            logger.debug(f"已清理 {len(dead_connections)} 个死连接")

    async def send_to(self, websocket: WebSocket, message: dict[str, Any]) -> bool:
        """向指定连接发送消息"""
        try:
            if websocket.client_state == WebSocketState.CONNECTED:
                await websocket.send_json(message)
                return True
        except Exception as e:
            logger.warning(f"发送消息到指定连接失败: {e}")
            await self.disconnect(websocket)
        return False

    async def broadcast_danmaku(self, danmaku_data: dict[str, Any]) -> None:
        """广播弹幕消息"""
        await self.broadcast({"type": "danmaku", "data": danmaku_data})

    async def broadcast_reply(self, reply_data: dict[str, Any]) -> None:
        """广播回复消息"""
        await self.broadcast({"type": "reply", "data": reply_data})

    async def broadcast_status(self, status: str, message: str) -> None:
        """广播状态消息"""
        await self.broadcast({"type": "status", "data": {"status": status, "message": message}})

    async def close_all(self) -> None:
        """关闭所有连接"""
        async with self._lock:
            connections = list(self._connections)

        for ws in connections:
            try:
                await ws.close()
            except Exception:
                pass

        async with self._lock:
            self._connections.clear()

        logger.info("所有 WebSocket 连接已关闭")


# 全局单例
ws_manager = WebSocketManager()
