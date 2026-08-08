"""
意图识别服务 - 用 LLM 对弹幕进行分类
"""

from __future__ import annotations

import logging
from typing import Optional

from app.config import get_intent_config
from app.models.schemas import Danmaku, IntentResult, IntentType
from app.services.llm_service import llm_service

logger = logging.getLogger("danmaku_rescue.intent_service")


class IntentService:
    """
    意图识别。

    将弹幕内容分类为：
    - PRODUCT: 关于某个具体产品的问题
    - GENERAL: 通用知识问题
    - CHITCHAT: 闲聊/打招呼/无意义
    """

    def __init__(self):
        self._enabled: bool = True

    @property
    def enabled(self) -> bool:
        return self._enabled

    def reload(self) -> None:
        """重新加载配置"""
        cfg = get_intent_config()
        self._enabled = cfg.get("enabled", True)
        logger.info(f"意图识别服务: enabled={self._enabled}")

    async def classify(self, danmaku: Danmaku) -> IntentResult:
        """
        对单条弹幕进行意图分类。

        Args:
            danmaku: 弹幕对象

        Returns:
            IntentResult 包含分类结果和置信度
        """
        if not self._enabled:
            # 未启用时默认返回 GENERAL
            return IntentResult(
                intent=IntentType.GENERAL,
                confidence=0.5,
            )

        cfg = get_intent_config()
        prompt_template = cfg.get("prompt", "")

        # 构建 prompt
        question = danmaku.content.strip()
        prompt = prompt_template.replace("{question}", question)

        system_prompt = "你是一个精确的意图分类器，只返回 JSON，不要多余解释。"

        try:
            result = await llm_service.chat_json(prompt, system_prompt)

            # 解析结果
            intent_str = result.get("intent", "GENERAL").upper()
            product_name = result.get("product_name")
            confidence = float(result.get("confidence", 0.8))

            # 验证意图类型
            try:
                intent = IntentType(intent_str)
            except ValueError:
                logger.warning(f"未知意图类型: {intent_str}，使用 GENERAL")
                intent = IntentType.GENERAL
                confidence = 0.5

            logger.info(f"意图分类结果: '{question[:30]}...' → {intent.value} (confidence={confidence:.2f})")

            return IntentResult(
                intent=intent,
                product_name=product_name if product_name else None,
                confidence=confidence,
            )

        except Exception as e:
            logger.error(f"意图分类失败: {e}")
            # 降级处理
            return self._fallback_classify(danmaku)

    def _fallback_classify(self, danmaku: Danmaku) -> IntentResult:
        """
        简单规则降级分类（LLM 调用失败时使用）。
        """
        content = danmaku.content.strip()

        # 闲聊关键词
        chitchat_keywords = ["你好", "hello", "hi", "666", "哈哈哈", "嗯", "哦", "啊", "？", "！"]
        for kw in chitchat_keywords:
            if kw in content.lower():
                return IntentResult(intent=IntentType.CHITCHAT, confidence=0.6)

        # 如果很短且没有问号，可能是闲聊
        if len(content) <= 4 and "？" not in content and "?" not in content:
            return IntentResult(intent=IntentType.CHITCHAT, confidence=0.5)

        # 默认通用问题
        return IntentResult(intent=IntentType.GENERAL, confidence=0.4)


# 全局单例
intent_service = IntentService()
