"""
LLM 相关 API - 模型列表查询等
"""

from __future__ import annotations

import logging

from fastapi import APIRouter

from app.models.schemas import APIResponse
from app.services.llm_service import llm_service

logger = logging.getLogger("danmaku_rescue.routers.llm")

router = APIRouter(prefix="/api/llm", tags=["LLM"])


@router.get("/models", response_model=APIResponse)
async def get_models():
    """
    获取上游 LLM 可用模型列表。

    如果调用失败，返回空列表（不报错）。
    """
    try:
        models = await llm_service.list_models()
        return APIResponse(success=True, data=models)
    except Exception as e:
        logger.warning(f"获取模型列表异常: {e}")
        return APIResponse(success=True, data=[])
