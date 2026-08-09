"""
回复生成 API - 接收勾选弹幕，调用 意图识别→RAG/搜索→LLM 生成回复
"""

from __future__ import annotations

import logging
import time
from typing import Any

from fastapi import APIRouter

from app.config import get_reply_config
from app.models.schemas import (
    APIResponse,
    Danmaku,
    IntentType,
    ReplyRequest,
    ReplyResult,
    ReplySource,
)
from app.services.intent_service import intent_service
from app.services.rag_service import rag_service
from app.services.search_service import search_service
from app.services.llm_service import llm_service
from app.core.ws_manager import ws_manager
from app.routers.history import save_reply_to_history

logger = logging.getLogger("danmakurescue.routers.reply")

router = APIRouter(prefix="/api", tags=["回复"])


@router.post("/reply", response_model=APIResponse)
async def generate_reply(request: ReplyRequest):
    """
    接收主播勾选的弹幕列表，生成回复。

    处理流程：
    1. 对每条弹幕进行意图识别
    2. 根据意图选择知识来源（PRODUCT→RAG, GENERAL→搜索, CHITCHAT→直接LLM）
    3. 组装上下文，调用 LLM 生成回复
    4. 通过 WebSocket 广播回复
    """
    if not request.danmaku_list:
        return APIResponse(success=False, message="弹幕列表为空")

    results: list[ReplyResult] = []

    for danmaku in request.danmaku_list:
        try:
            result = await _process_single_danmaku(danmaku)
            results.append(result)

            # 通过 WebSocket 广播每条回复
            await ws_manager.broadcast_reply(result.model_dump())

            # 记录到历史
            save_reply_to_history(result)

        except Exception as e:
            logger.error(f"处理弹幕失败 (id={danmaku.id}): {e}")
            err_result = ReplyResult(
                danmaku_id=danmaku.id,
                danmaku_content=danmaku.content,
                reply=f"处理失败: {e}",
                intent=IntentType.GENERAL,
                source=ReplySource.LLM,
            )
            results.append(err_result)
            save_reply_to_history(err_result)

    return APIResponse(
        success=True,
        data=[r.model_dump() for r in results],
        message=f"已处理 {len(results)} 条弹幕",
    )


async def _process_single_danmaku(danmaku: Danmaku) -> ReplyResult:
    """处理单条弹幕，生成回复（带链路追踪）"""
    trace_start = time.time()
    trace_log = []

    def trace(step: str):
        elapsed = time.time() - trace_start
        trace_log.append(f"[{elapsed:.2f}s] {step}")
        logger.info(f"[链路追踪] {step} (累计 {elapsed:.2f}s)")

    trace("开始处理")

    # Step 1: 意图识别
    intent_result = await intent_service.classify(danmaku)
    intent = intent_result.intent
    trace(f"意图识别完成: {intent.value}")

    # Step 2: 根据意图获取上下文
    context = ""
    source = ReplySource.LLM  # 默认来源

    if intent == IntentType.PRODUCT:
        # 产品类 → RAG 检索
        search_query = danmaku.content
        if intent_result.product_name:
            search_query = f"{intent_result.product_name} {danmaku.content}"

        rag_results = rag_service.search(search_query)
        if rag_results:
            context = "\n\n".join(r["chunk"] for r in rag_results)
            source = ReplySource.RAG
            trace(f"RAG 检索完成: {len(rag_results)} 条")
        else:
            # RAG 无结果，尝试搜索
            context = await search_service.search_and_format(danmaku.content)
            source = ReplySource.SEARCH
            trace("联网搜索完成（RAG无结果）")

    elif intent == IntentType.GENERAL:
        # 通用知识 → 联网搜索
        context = await search_service.search_and_format(danmaku.content)
        source = ReplySource.SEARCH
        trace("联网搜索完成")

    else:
        # CHITCHAT → 直接 LLM
        context = "（闲聊，无需额外知识）"
        source = ReplySource.LLM
        trace("跳过检索（闲聊）")

    # Step 3: 调用 LLM 生成回复
    reply_cfg = get_reply_config()
    max_length = reply_cfg.get("max_length", 50)
    style = reply_cfg.get("style", "自然")
    custom_prompt = reply_cfg.get("custom_prompt", "")

    # 构建 system prompt
    if style == "自定义" and custom_prompt:
        # 使用用户自定义的提示词
        system_prompt = f"{custom_prompt}\n\n要求：回复简短，{max_length}字以内。"
    else:
        # 使用预设风格
        system_prompt = f"""你是一个直播助手，帮主播快速回答观众弹幕。
要求：
- 简短直接，{max_length}字以内
- 风格：{style}
- 针对弹幕内容给出具体回答，不要说套话
- 不要引导观众"刷弹幕"、"点关注"、"看评论区"
- 不要说"根据搜索结果"、"根据资料"之类的话
- 如果参考资料有相关信息，用这些信息回答
- 如果没有相关信息，根据自己的知识简要回答
- 直接给答案，不要加"亲"、"家人们"等称呼"""

    # 构建 user prompt
    if context and context not in ["（无搜索结果）", "（闲聊，无需额外知识）"]:
        prompt = f"观众弹幕：{danmaku.content}\n\n参考资料：\n{context}\n\n请直接回答观众的问题："
    else:
        prompt = f"观众弹幕：{danmaku.content}\n\n请简要回答："

    trace("开始调用 LLM")
    try:
        # 推理模型需要更多 token（思考+回复），给 3 倍余量
        reply_text = await llm_service.chat(prompt, system_prompt, max_tokens=max_length * 3)
        trace(f"LLM 回复完成: {len(reply_text)} 字")
    except Exception as e:
        logger.error(f"LLM 生成回复失败: {e}")
        reply_text = f"（回复生成失败: {e}）"
        trace(f"LLM 失败: {e}")

    total_time = time.time() - trace_start
    logger.info(f"[链路追踪] 总耗时 {total_time:.2f}s | {' → '.join(trace_log)}")

    return ReplyResult(
        danmaku_id=danmaku.id,
        danmaku_content=danmaku.content,
        reply=reply_text,
        intent=intent,
        source=source,
        context=context[:200] if context else None,  # 截断上下文避免过长
    )
