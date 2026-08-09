"""
LLM 调用服务 - OpenAI 兼容接口（支持 DeepSeek / Qwen / OpenAI / Ollama）
"""

from __future__ import annotations

import json
import logging
from typing import Any, Optional

import httpx
from openai import AsyncOpenAI, APIError, APIConnectionError

from app.config import get_llm_config

logger = logging.getLogger("danmakurescue.llm_service")


class LLMService:
    """
    LLM 调用封装。

    支持所有 OpenAI 兼容接口：
    - DeepSeek
    - Qwen (通义千问)
    - OpenAI
    - Ollama (本地) - 使用原生 API
    - 其他兼容接口
    """

    def __init__(self):
        self._client: Optional[AsyncOpenAI] = None
        self._config: dict[str, Any] = {}
        self._refresh_client()

    def _refresh_client(self) -> None:
        """根据配置创建/重建 OpenAI 客户端"""
        cfg = get_llm_config()
        self._config = cfg

        api_key = cfg.get("api_key", "") or "not-needed"  # ollama 不需要 key
        base_url = cfg.get("base_url", "https://api.deepseek.com")
        model = cfg.get("model", "deepseek-chat")

        self._client = AsyncOpenAI(
            api_key=api_key,
            base_url=base_url,
        )
        logger.info(f"LLM 客户端已初始化: provider={cfg.get('provider')}, model={model}, base_url={base_url}")

    def reload(self) -> None:
        """重新加载配置并重建客户端"""
        self._refresh_client()

    def _is_ollama(self) -> bool:
        """检查是否使用 Ollama"""
        cfg = self._config
        provider = cfg.get("provider", "")
        base_url = cfg.get("base_url", "")
        # provider 明确是 ollama，或者 base_url 指向本地且 provider 不是其他云服务商
        if provider.lower() == "ollama":
            return True
        if ("localhost" in base_url or "127.0.0.1" in base_url) and provider.lower() not in ("deepseek", "openai", "qwen"):
            return True
        return False

    async def _call_ollama_native(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> str:
        """使用 Ollama 原生 API 调用"""
        cfg = self._config
        model = cfg.get("model", "qwen3:8b")
        base_url = cfg.get("base_url", "http://localhost:11434")
        temp = temperature if temperature is not None else cfg.get("temperature", 0.3)
        tokens = max_tokens if max_tokens is not None else cfg.get("max_tokens", 100)

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        # Ollama 原生 API 端点
        url = base_url.rstrip("/") + "/api/chat"
        payload = {
            "model": model,
            "messages": messages,
            "stream": False,
            "think": False,  # 关闭思考模式
            "options": {
                "temperature": temp,
                "num_predict": tokens,
            }
        }

        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            data = response.json()

        content = data.get("message", {}).get("content", "")
        logger.debug(f"Ollama 响应 (model={model}): {content[:100]}...")
        return content.strip()

    async def chat(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> str:
        """
        发送单轮对话请求，返回文本响应。
        """
        if not self._client:
            self._refresh_client()

        # Ollama 使用原生 API
        if self._is_ollama():
            return await self._call_ollama_native(prompt, system_prompt, temperature, max_tokens)

        # 其他模型使用 OpenAI 兼容 API
        cfg = self._config
        model = cfg.get("model", "deepseek-chat")
        temp = temperature if temperature is not None else cfg.get("temperature", 0.3)
        tokens = max_tokens if max_tokens is not None else cfg.get("max_tokens", 100)

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        try:
            response = await self._client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temp,
                max_tokens=tokens,
            )
            choice = response.choices[0]
            content = choice.message.content or ""
            logger.debug(f"LLM 响应 (model={model}): {content[:100]}...")
            return content.strip()

        except APIConnectionError as e:
            logger.error(f"LLM API 连接失败: {e}")
            raise RuntimeError(f"无法连接 LLM 服务: {e}") from e
        except APIError as e:
            logger.error(f"LLM API 错误 (status={e.status_code}): {e.message}")
            raise RuntimeError(f"LLM 服务返回错误: {e.message}") from e
        except Exception as e:
            logger.error(f"LLM 调用异常: {e}")
            raise RuntimeError(f"LLM 调用失败: {e}") from e

    async def chat_json(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
    ) -> dict[str, Any]:
        """
        发送请求并期望 JSON 格式响应。
        自动解析 LLM 返回的 JSON。
        """
        # JSON 响应需要更多 token（思考+JSON输出）
        raw = await self.chat(prompt, system_prompt, max_tokens=300)

        # 尝试提取 JSON（LLM 可能返回 ```json ... ```）
        text = raw.strip()
        if text.startswith("```"):
            # 去掉 markdown 代码块
            lines = text.split("\n")
            # 去掉首尾的 ``` 行
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]
            text = "\n".join(lines)

        # 处理双花括号 {{...}} → {...}
        if text.startswith("{{") and text.endswith("}}"):
            text = text[1:-1]  # 去掉外层一个花括号

        try:
            return json.loads(text)
        except json.JSONDecodeError:
            # 尝试找到第一个 { 和最后一个 }
            start = text.find("{")
            end = text.rfind("}")
            if start != -1 and end != -1 and end > start:
                json_text = text[start:end + 1]
                # 再次处理双花括号
                if json_text.startswith("{{") and json_text.endswith("}}"):
                    json_text = json_text[1:-1]
                try:
                    return json.loads(json_text)
                except json.JSONDecodeError:
                    pass
            logger.warning(f"LLM 返回非 JSON 内容: {raw[:200]}")
            return {"raw": raw}

    async def list_models(self) -> list[dict]:
        """获取上游 LLM 可用模型列表（调用 /v1/models）"""
        if not self._client:
            self._refresh_client()

        try:
            models_resp = await self._client.models.list()
            result = []
            for m in models_resp.data:
                result.append({"id": m.id, "name": m.id})
            return result
        except Exception as e:
            logger.warning(f"获取模型列表失败: {e}")
            return []


# 全局单例
llm_service = LLMService()
