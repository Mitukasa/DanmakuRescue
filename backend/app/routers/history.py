"""
历史记录 API - 回复历史查询（分页）
"""

from __future__ import annotations

import json
import logging
import os
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Query

from app.models.schemas import APIResponse, ReplyResult

logger = logging.getLogger("danmaku_rescue.routers.history")

router = APIRouter(prefix="/api", tags=["历史"])

# 历史文件路径（相对于 backend/）
_DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data")
_HISTORY_FILE = os.path.join(_DATA_DIR, "history.json")
_MAX_RECORDS = 1000


def _ensure_file() -> None:
    """确保 history.json 存在"""
    os.makedirs(_DATA_DIR, exist_ok=True)
    if not os.path.exists(_HISTORY_FILE):
        with open(_HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump([], f, ensure_ascii=False)


def _load_history() -> list[dict[str, Any]]:
    """读取历史记录"""
    _ensure_file()
    try:
        with open(_HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError) as e:
        logger.warning(f"历史记录文件损坏，重置: {e}")
        with open(_HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump([], f, ensure_ascii=False)
        return []


def _save_history(records: list[dict[str, Any]]) -> None:
    """保存历史记录"""
    _ensure_file()
    with open(_HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)


def save_reply_to_history(result: ReplyResult) -> None:
    """将一条回复结果追加到历史记录"""
    try:
        records = _load_history()
        record = result.model_dump()
        record["created_at"] = datetime.now(timezone.utc).isoformat()
        records.append(record)

        # 超过上限时删除最旧的
        if len(records) > _MAX_RECORDS:
            records = records[-_MAX_RECORDS:]

        _save_history(records)
    except Exception as e:
        logger.error(f"保存历史记录失败: {e}")


@router.get("/history", response_model=APIResponse)
async def get_history(
    page: int = Query(default=1, ge=1, description="页码"),
    page_size: int = Query(default=20, ge=1, le=100, description="每页条数"),
):
    """
    获取回复历史记录（分页）。

    返回格式:
    { "success": true, "data": { "items": [...], "total": 100, "page": 1 } }
    """
    records = _load_history()

    # 按时间倒序（最新的在前面）
    records = list(reversed(records))

    total = len(records)
    start = (page - 1) * page_size
    end = start + page_size
    items = records[start:end]

    return APIResponse(
        success=True,
        data={
            "items": items,
            "total": total,
            "page": page,
        },
    )
