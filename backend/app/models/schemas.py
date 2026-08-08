"""
Pydantic 数据模型 - 对应 shared/types.ts 的类型定义
"""

from __future__ import annotations

from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


# ============ 弹幕 ============

class DanmakuType(str, Enum):
    CHAT = "chat"
    GIFT = "gift"
    ENTER = "enter"
    LIKE = "like"


class Danmaku(BaseModel):
    id: str
    platform: str = Field(default="bilibili", description="平台: bilibili / douyin / kuaishou")
    user_id: str
    username: str
    content: str
    timestamp: float
    type: DanmakuType = DanmakuType.CHAT
    raw: Optional[Any] = None


# ============ 意图 ============

class IntentType(str, Enum):
    PRODUCT = "PRODUCT"
    GENERAL = "GENERAL"
    CHITCHAT = "CHITCHAT"


class IntentResult(BaseModel):
    intent: IntentType
    product_name: Optional[str] = None
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)


# ============ 回复 ============

class ReplySource(str, Enum):
    RAG = "rag"
    SEARCH = "search"
    LLM = "llm"


class ReplyRequest(BaseModel):
    danmaku_list: list[Danmaku] = Field(default_factory=list, description="主播勾选的弹幕列表")


class ReplyResult(BaseModel):
    danmaku_id: str
    danmaku_content: str
    reply: str
    intent: IntentType
    source: ReplySource
    context: Optional[str] = None


# ============ 历史记录 ============

class HistoryRecord(BaseModel):
    """回复历史记录条目"""
    danmaku_id: str
    danmaku_content: str
    reply: str
    intent: IntentType
    source: ReplySource
    context: Optional[str] = None
    created_at: str = Field(description="ISO 格式时间戳")


# ============ 知识库 ============

class KnowledgeDoc(BaseModel):
    id: str
    filename: str
    content_type: str = Field(description="pdf / txt / docx")
    size: int
    uploaded_at: str
    chunk_count: int


class KnowledgeSearchResult(BaseModel):
    doc_id: str
    chunk: str
    score: float
    metadata: dict[str, Any] = Field(default_factory=dict)


# ============ WebSocket 事件 ============

class ServerEvent(BaseModel):
    """服务端 → 客户端事件"""
    type: str  # danmaku / reply / status
    data: Any


class ClientEvent(BaseModel):
    """客户端 → 服务端事件"""
    type: str  # select_danmaku / clear_selection / config_update
    data: Optional[Any] = None


# ============ 配置 ============

class LLMConfig(BaseModel):
    provider: str = "deepseek"
    model: str = "deepseek-chat"
    max_tokens: int = 100


class ReplyConfig(BaseModel):
    max_length: int = 50
    style: str = "口语化"


class SearchConfig(BaseModel):
    enabled: bool = True
    engine: str = "duckduckgo"


class AppConfig(BaseModel):
    llm: LLMConfig = Field(default_factory=LLMConfig)
    reply: ReplyConfig = Field(default_factory=ReplyConfig)
    search: SearchConfig = Field(default_factory=SearchConfig)


# ============ API 响应包装 ============

class APIResponse(BaseModel):
    """统一 API 响应格式"""
    success: bool = True
    data: Any = None
    message: str = ""


class PaginatedResponse(BaseModel):
    """分页响应"""
    success: bool = True
    data: list[Any] = Field(default_factory=list)
    total: int = 0
    message: str = ""
