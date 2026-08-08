"""
联网搜索服务 - DuckDuckGo 搜索
"""

from __future__ import annotations

import asyncio
import logging
from typing import Any, Optional

from app.config import get_search_config

logger = logging.getLogger("danmaku_rescue.search_service")


class SearchService:
    """
    联网搜索服务。

    使用 duckduckgo-search 库进行实时网络搜索，
    为 GENERAL 类意图提供补充上下文。
    """

    def __init__(self):
        self._enabled: bool = True
        self._max_results: int = 5

    def reload(self) -> None:
        """重新加载配置"""
        cfg = get_search_config()
        self._enabled = cfg.get("enabled", True)
        self._max_results = cfg.get("max_results", 5)
        logger.info(f"搜索服务: enabled={self._enabled}, max_results={self._max_results}")

    @property
    def enabled(self) -> bool:
        return self._enabled

    async def search(self, query: str, max_results: Optional[int] = None) -> list[dict[str, Any]]:
        """
        搜索查询。

        Args:
            query: 搜索关键词
            max_results: 返回条数

        Returns:
            搜索结果列表，每项包含 title, body, href
        """
        if not self._enabled:
            logger.debug("搜索服务已禁用")
            return []

        k = max_results or self._max_results

        try:
            # 在线程池中运行同步的 duckduckgo-search
            loop = asyncio.get_running_loop()
            results = await loop.run_in_executor(None, self._sync_search, query, k)
            logger.info(f"搜索 '{query[:30]}...' → {len(results)} 条结果")
            return results

        except ImportError:
            logger.error("duckduckgo-search 未安装，请运行: pip install duckduckgo-search")
            return []
        except Exception as e:
            logger.error(f"搜索失败: {e}")
            return []

    def _sync_search(self, query: str, max_results: int) -> list[dict[str, Any]]:
        """同步搜索（在线程池中运行）"""
        try:
            from duckduckgo_search import DDGS
        except ImportError:
            logger.error("duckduckgo-search 库未安装")
            return []

        try:
            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=max_results))

            return [
                {
                    "title": r.get("title", ""),
                    "body": r.get("body", ""),
                    "href": r.get("href", ""),
                }
                for r in results
            ]
        except Exception as e:
            logger.error(f"DuckDuckGo 搜索异常: {e}")
            return []

    async def search_and_format(self, query: str, max_results: Optional[int] = None) -> str:
        """
        搜索并格式化为上下文字符串。

        Returns:
            格式化后的搜索结果文本
        """
        results = await self.search(query, max_results)

        if not results:
            return "（无搜索结果）"

        parts = []
        for i, r in enumerate(results, 1):
            title = r.get("title", "")
            body = r.get("body", "")
            if body:
                parts.append(f"[{i}] {title}\n{body}")

        return "\n\n".join(parts) if parts else "（无搜索结果）"


# 全局单例
search_service = SearchService()
