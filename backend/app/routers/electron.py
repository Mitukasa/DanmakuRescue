"""
Electron 悬浮窗控制 API
"""

from fastapi import APIRouter

from app.models.schemas import APIResponse
from app.services.electron_service import electron_service

router = APIRouter(prefix="/api/electron", tags=["悬浮窗控制"])


@router.get("/status")
async def get_status():
    """获取悬浮窗运行状态"""
    return APIResponse(success=True, data=electron_service.get_status())


@router.post("/start")
async def start():
    """启动悬浮窗"""
    result = await electron_service.start()
    return APIResponse(
        success=result["running"],
        data=result,
        message=result["message"],
    )


@router.post("/stop")
async def stop():
    """停止悬浮窗"""
    result = await electron_service.stop()
    return APIResponse(
        success=True,
        data=result,
        message=result["message"],
    )
