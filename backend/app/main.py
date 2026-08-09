"""
FastAPI 主入口 - 应用创建、CORS、路由注册、生命周期管理
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import load_config, get_server_config, get_config, update_config, get_platforms_config
from app.models.schemas import APIResponse, AppConfig
from app.routers.ws import register_danmaku_callback
from app.services.llm_service import llm_service
from app.services.intent_service import intent_service
from app.services.search_service import search_service

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("danmakurescue")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """应用生命周期管理"""
    logger.info("=" * 50)
    logger.info("DanmakuRescue后端启动中...")
    logger.info("=" * 50)

    # 加载配置
    try:
        cfg = load_config()
        logger.info(f"配置加载成功: LLM={cfg.get('llm', {}).get('provider', '未配置')}")
    except FileNotFoundError as e:
        logger.warning(f"配置文件未找到: {e}，使用默认配置")

    # 初始化各服务
    llm_service.reload()
    intent_service.reload()
    search_service.reload()

    # 注册弹幕回调（弹幕 → WebSocket 广播）
    register_danmaku_callback()

    # 启动时自动连接已配置的弹幕平台
    from app.services.danmaku_service import danmaku_service
    platforms_cfg = get_platforms_config()
    has_enabled = any(
        p.get("enabled") and p.get("room_id")
        for p in [platforms_cfg.get("bilibili", {}), platforms_cfg.get("douyin", {})]
    )
    if has_enabled:
        results = await danmaku_service.start_all()
        logger.info(f"自动启动弹幕服务: {results}")

    server_cfg = get_server_config()
    host = server_cfg.get("host", "127.0.0.1")
    port = server_cfg.get("port", 8000)
    logger.info(f"服务地址: http://{host}:{port}")
    logger.info(f"WebSocket: ws://{host}:{port}/ws")
    logger.info("=" * 50)

    yield

    # 关闭
    logger.info("DanmakuRescue后端关闭中...")
    from app.services.danmaku_service import danmaku_service
    await danmaku_service.stop()

    from app.core.ws_manager import ws_manager
    await ws_manager.close_all()
    logger.info("已关闭")


def create_app() -> FastAPI:
    """创建 FastAPI 应用"""
    app = FastAPI(
        title="DanmakuRescue后端",
        description="直播弹幕智能回复系统 - 弹幕获取 → 意图识别 → RAG/搜索 → LLM 回复",
        version="0.1.0",
        lifespan=lifespan,
    )

    # CORS 中间件
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # 开发阶段允许所有来源
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # 注册路由
    from app.routers import danmaku, reply, knowledge, history, llm, electron
    from app.routers.ws import router as ws_router

    app.include_router(ws_router)
    app.include_router(danmaku.router)
    app.include_router(reply.router)
    app.include_router(knowledge.router)
    app.include_router(history.router)
    app.include_router(llm.router)
    app.include_router(electron.router)

    # 配置 API（直接定义在 main 中，避免单独文件）
    _register_config_routes(app)

    # 健康检查
    @app.get("/api/health", tags=["系统"])
    async def health_check():
        return APIResponse(
            success=True,
            data={"status": "ok", "version": "0.1.0"},
        )

    return app


def _register_config_routes(app: FastAPI) -> None:
    """注册配置相关 API"""

    @app.get("/api/config", tags=["配置"])
    async def get_app_config():
        """获取当前配置（隐藏敏感信息）"""
        cfg = get_config()
        # 返回前端需要的配置结构
        safe_config = {
            "llm": {
                "provider": cfg.get("llm", {}).get("provider", ""),
                "model": cfg.get("llm", {}).get("model", ""),
                "max_tokens": cfg.get("llm", {}).get("max_tokens", 256),
                "has_api_key": bool(cfg.get("llm", {}).get("api_key", "")),
                "base_url": cfg.get("llm", {}).get("base_url", ""),
                "temperature": cfg.get("llm", {}).get("temperature", 0.3),
            },
            "reply": {
                "max_length": cfg.get("reply", {}).get("max_length", 50),
                "style": cfg.get("reply", {}).get("style", "口语化"),
            },
            "search": {
                "enabled": cfg.get("search", {}).get("enabled", True),
                "engine": cfg.get("search", {}).get("engine", "duckduckgo"),
            },
            "platforms": cfg.get("platforms", {}),
        }
        return APIResponse(success=True, data=safe_config)

    @app.put("/api/config", tags=["配置"])
    async def update_app_config(section: str, updates: dict):
        """
        更新配置。

        Args:
            section: 配置段落 (llm / reply / search)
            updates: 要更新的字段
        """
        allowed_sections = {"llm", "reply", "search", "rag", "intent", "platforms"}
        if section not in allowed_sections:
            return APIResponse(
                success=False,
                message=f"不支持的配置段落: {section}，允许: {', '.join(allowed_sections)}",
            )

        try:
            new_cfg = update_config(section, updates)

            # 重新加载相关服务
            if section == "llm":
                llm_service.reload()
            elif section == "intent":
                intent_service.reload()
            elif section == "search":
                search_service.reload()
            elif section == "platforms":
                # 保存平台配置后，自动连接/断开弹幕
                from app.services.danmaku_service import danmaku_service
                results = await danmaku_service.start_all()
                logger.info(f"平台配置更新，弹幕服务状态: {results}")

            return APIResponse(success=True, message=f"配置 {section} 已更新")
        except Exception as e:
            return APIResponse(success=False, message=f"更新失败: {e}")


# 创建默认应用实例
app = create_app()
