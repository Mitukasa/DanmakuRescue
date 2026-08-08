"""
弹幕相关 API
"""

from __future__ import annotations

import logging

from fastapi import APIRouter

from app.models.schemas import APIResponse
from app.services.danmaku_service import danmaku_service

logger = logging.getLogger("danmaku_rescue.routers.danmaku")

router = APIRouter(prefix="/api/danmaku", tags=["弹幕"])


@router.get("/status", response_model=APIResponse)
async def get_danmaku_status():
    """获取弹幕服务状态"""
    return APIResponse(
        success=True,
        data={
            "running": danmaku_service.running,
            "mode": "mock",  # MVP 阶段只有模拟模式
        },
    )


@router.post("/mock/start", response_model=APIResponse)
async def start_mock_danmaku(interval: float = 3.0):
    """启动模拟弹幕"""
    await danmaku_service.start_mock(interval=interval)
    return APIResponse(
        success=True,
        message=f"模拟弹幕已启动，间隔 {interval}s",
    )


@router.post("/mock/stop", response_model=APIResponse)
async def stop_mock_danmaku():
    """停止模拟弹幕"""
    await danmaku_service.stop()
    return APIResponse(success=True, message="模拟弹幕已停止")
