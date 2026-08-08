"""
弹幕相关 API - 支持真实弹幕(B站/BarrageGrab) + 模拟弹幕
"""

from __future__ import annotations

import logging

from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional

from app.models.schemas import APIResponse
from app.services.danmaku_service import danmaku_service

logger = logging.getLogger("danmaku_rescue.routers.danmaku")

router = APIRouter(prefix="/api/danmaku", tags=["弹幕"])


# === 请求模型 ===

class StartBilibiliRequest(BaseModel):
    room_id: int

class StartDouyinRequest(BaseModel):
    live_id: str

class StartBarrageGrabRequest(BaseModel):
    ws_url: str = "ws://127.0.0.1:8888"


# === API ===

@router.get("/status", response_model=APIResponse)
async def get_danmaku_status():
    """获取弹幕服务状态（包含各平台连接情况）"""
    return APIResponse(success=True, data=danmaku_service.get_status())


@router.post("/start", response_model=APIResponse)
async def start_all_danmaku():
    """根据配置启动所有已启用的平台弹幕"""
    results = await danmaku_service.start_all()
    return APIResponse(success=True, data=results, message="弹幕服务启动完成")


@router.post("/bilibili/start", response_model=APIResponse)
async def start_bilibili(req: StartBilibiliRequest):
    """连接 B站直播间弹幕"""
    ok = await danmaku_service.start_bilibili(req.room_id)
    if ok:
        return APIResponse(success=True, message=f"B站弹幕已连接: room_id={req.room_id}")
    return APIResponse(success=False, message="B站连接失败，请检查房间号")


@router.post("/douyin/start", response_model=APIResponse)
async def start_douyin(req: StartDouyinRequest):
    """连接抖音直播间弹幕"""
    ok = await danmaku_service.start_douyin(req.live_id)
    if ok:
        return APIResponse(success=True, message=f"抖音弹幕已连接: live_id={req.live_id}")
    return APIResponse(success=False, message="抖音连接失败，请检查直播间ID")


@router.post("/barrage_grab/start", response_model=APIResponse)
async def start_barrage_grab(req: Optional[StartBarrageGrabRequest] = None):
    """连接 BarrageGrab WebSocket（抖音/快手/视频号等）"""
    ws_url = req.ws_url if req else "ws://127.0.0.1:8888"
    ok = await danmaku_service.start_barrage_grab(ws_url)
    if ok:
        return APIResponse(success=True, message=f"BarrageGrab 已连接: {ws_url}")
    return APIResponse(success=False, message="BarrageGrab 连接失败，请确认 BarrageGrab 已启动")


@router.post("/mock/start", response_model=APIResponse)
async def start_mock(interval: float = 3.0):
    """启动模拟弹幕（测试用）"""
    await danmaku_service.start_mock(interval=interval)
    return APIResponse(success=True, message=f"模拟弹幕已启动，间隔 {interval}s")


@router.post("/test/bilibili", response_model=APIResponse)
async def test_bilibili(room_id: int):
    """测试 B站直播间连接"""
    result = await danmaku_service.test_bilibili(room_id)
    return APIResponse(**result)


@router.post("/test/douyin", response_model=APIResponse)
async def test_douyin(live_id: str):
    """测试抖音直播间连接"""
    result = await danmaku_service.test_douyin(live_id)
    return APIResponse(**result)


@router.post("/stop", response_model=APIResponse)
async def stop_all():
    """停止所有弹幕获取"""
    await danmaku_service.stop()
    return APIResponse(success=True, message="弹幕服务已全部停止")
