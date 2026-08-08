"""
弹幕获取服务 - 支持 B站(blivedm) + 抖音直连 + BarrageGrab(多平台) + 模拟弹幕
"""

from __future__ import annotations

import asyncio
import json
import logging
import random
import sys
import os
import time
import uuid
from typing import Any, Callable, Coroutine, Optional

import aiohttp

from app.config import get_platforms_config, get_config
from app.models.schemas import Danmaku, DanmakuType

logger = logging.getLogger("danmaku_rescue.danmaku_service")


# 确保 vendor 目录在 Python 路径中
_vendor_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "vendor")
if _vendor_dir not in sys.path:
    sys.path.insert(0, _vendor_dir)


# === 模拟弹幕样本（测试用）===
_MOCK_USERS = [
    ("10001", "小明"), ("10002", "大力"), ("10003", "吃货"),
    ("10004", "小红"), ("10005", "路人甲"), ("10006", "买买买"),
]
_MOCK_DANMAKUS = [
    "这个多少钱？", "有优惠券吗？", "保质期多久？", "这个有红色的吗？",
    "能不能包邮？", "什么时候发货？", "成分是什么？", "适合敏感肌吗？",
    "和XX比哪个好？", "孕妇能用吗？", "主播好漂亮", "666666", "哈哈哈",
]


class DanmakuService:
    """
    弹幕获取服务 - 统一管理多平台弹幕。

    支持：
    - B站：通过 blivedm 库直连
    - 抖音：通过 protobuf 协议直连
    - BarrageGrab（快手/视频号等）：通过 WebSocket
    - 模拟弹幕：开发测试用
    """

    def __init__(self):
        self._mock_task: Optional[asyncio.Task] = None
        self._running = False
        self._callback: Optional[Callable[[Danmaku], Coroutine[Any, Any, None]]] = None

        # B站 blivedm
        self._blive_client: Optional[Any] = None
        self._blive_session: Optional[aiohttp.ClientSession] = None

        # 抖音直连
        self._douyin_service: Optional[Any] = None

        # BarrageGrab WebSocket
        self._bg_ws: Optional[aiohttp.ClientWebSocketResponse] = None
        self._bg_task: Optional[asyncio.Task] = None

    @property
    def running(self) -> bool:
        return self._running

    def set_callback(self, callback: Callable[[Danmaku], Coroutine[Any, Any, None]]) -> None:
        """设置弹幕到达回调"""
        self._callback = callback

    async def _emit(self, danmaku: Danmaku) -> None:
        """触发回调"""
        if self._callback:
            try:
                await self._callback(danmaku)
            except Exception as e:
                logger.error(f"弹幕回调处理失败: {e}")

    # ========== 启动/停止 ==========

    async def start_all(self) -> dict:
        """根据配置启动所有已启用的平台"""
        cfg = get_platforms_config()
        results = {}

        # B站
        bili = cfg.get("bilibili", {})
        if bili.get("enabled") and bili.get("room_id"):
            ok = await self.start_bilibili(int(bili["room_id"]))
            results["bilibili"] = "connected" if ok else "failed"

        # 抖音
        douyin = cfg.get("douyin", {})
        if douyin.get("enabled") and douyin.get("room_id"):
            ok = await self.start_douyin(str(douyin["room_id"]))
            results["douyin"] = "connected" if ok else "failed"

        # BarrageGrab（快手/视频号等）
        bg_cfg = cfg.get("barrage_grab", {})
        if bg_cfg.get("enabled"):
            ws_url = bg_cfg.get("ws_url", "ws://127.0.0.1:8888")
            ok = await self.start_barrage_grab(ws_url)
            results["barrage_grab"] = "connected" if ok else "failed"

        if not results:
            results["status"] = "no_platform_enabled"

        self._running = any(v == "connected" for v in results.values())
        return results

    async def stop(self) -> None:
        """停止所有弹幕获取"""
        self._running = False

        # 停止模拟弹幕
        if self._mock_task:
            self._mock_task.cancel()
            try:
                await self._mock_task
            except asyncio.CancelledError:
                pass
            self._mock_task = None

        # 停止 B站
        if self._blive_client:
            try:
                self._blive_client.stop()
                await self._blive_client.join()
                await self._blive_client.stop_and_close()
            except Exception as e:
                logger.debug(f"关闭 blivedm: {e}")
            self._blive_client = None

        if self._blive_session:
            await self._blive_session.close()
            self._blive_session = None

        # 停止抖音
        if self._douyin_service:
            try:
                await self._douyin_service.stop()
            except Exception as e:
                logger.debug(f"关闭抖音服务: {e}")
            self._douyin_service = None

        # 停止 BarrageGrab
        if self._bg_ws:
            await self._bg_ws.close()
            self._bg_ws = None
        if self._bg_task:
            self._bg_task.cancel()
            try:
                await self._bg_task
            except asyncio.CancelledError:
                pass
            self._bg_task = None

        logger.info("弹幕服务已全部停止")

    # ========== B站 (blivedm) ==========

    async def start_bilibili(self, room_id: int) -> bool:
        """连接 B站直播间"""
        try:
            sys_path_hack()
            import blivedm
        except ImportError:
            logger.error("blivedm 库未找到")
            return False

        try:
            # 创建 aiohttp session
            self._blive_session = aiohttp.ClientSession()

            # 创建客户端
            self._blive_client = blivedm.BLiveClient(
                room_id=room_id,
                session=self._blive_session,
            )

            # 设置 handler
            handler = _BLiveHandler(self._emit)
            self._blive_client.set_handler(handler)

            # 启动（非阻塞）
            self._blive_client.start()
            self._running = True
            logger.info(f"B站弹幕已连接: room_id={room_id}")
            return True

        except Exception as e:
            logger.error(f"B站连接失败: {e}")
            return False

    # ========== 抖音 (protobuf 直连) ==========

    async def start_douyin(self, live_id: str) -> bool:
        """连接抖音直播间弹幕"""
        try:
            from app.services.douyin_service import DouyinDanmakuService
        except ImportError as e:
            logger.error(f"抖音弹幕服务导入失败: {e}")
            return False

        try:
            self._douyin_service = DouyinDanmakuService()
            self._douyin_service.set_callback(self._emit)
            ok = await self._douyin_service.start(live_id)
            if ok:
                self._running = True
                logger.info(f"抖音弹幕已连接: live_id={live_id}")
            return ok
        except Exception as e:
            logger.error(f"抖音连接失败: {e}")
            return False

    # ========== BarrageGrab (多平台 WebSocket) ==========

    async def start_barrage_grab(self, ws_url: str = "ws://127.0.0.1:8888") -> bool:
        """连接 BarrageGrab WebSocket 服务器"""
        try:
            session = aiohttp.ClientSession()
            self._bg_ws = await session.ws_connect(ws_url)
            self._bg_task = asyncio.create_task(self._bg_listen_loop())
            self._running = True
            logger.info(f"BarrageGrab 已连接: {ws_url}")
            return True
        except Exception as e:
            logger.error(f"BarrageGrab 连接失败: {e}")
            return False

    async def _bg_listen_loop(self) -> None:
        """监听 BarrageGrab WebSocket 消息"""
        try:
            async for msg in self._bg_ws:
                if msg.type == aiohttp.WSMsgType.TEXT:
                    try:
                        data = json.loads(msg.data)
                        await self._handle_bg_message(data)
                    except json.JSONDecodeError:
                        pass
                elif msg.type == aiohttp.WSMsgType.ERROR:
                    logger.error(f"BarrageGrab WS 错误: {self._bg_ws.exception()}")
                    break
                elif msg.type == aiohttp.WSMsgType.CLOSED:
                    break
        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.error(f"BarrageGrab 监听异常: {e}")

    async def _handle_bg_message(self, data: dict) -> None:
        """处理 BarrageGrab 消息"""
        msg_type = data.get("Type", 0)

        # Type 3 = 弹幕
        if msg_type == 3:
            user = data.get("User", {})
            danmaku = Danmaku(
                id=str(data.get("MsgId", uuid.uuid4().hex[:8])),
                platform=data.get("Platform", "unknown"),
                user_id=str(user.get("Uid", "")),
                username=user.get("Nickname", "未知用户"),
                content=data.get("Content", ""),
                timestamp=time.time(),
                type=DanmakuType.CHAT,
                raw=data,
            )
            await self._emit(danmaku)

        # Type 5 = 礼物
        elif msg_type == 5:
            user = data.get("User", {})
            danmaku = Danmaku(
                id=str(uuid.uuid4().hex[:8]),
                platform=data.get("Platform", "unknown"),
                user_id=str(user.get("Uid", "")),
                username=user.get("Nickname", "未知用户"),
                content=f"赠送 {data.get('GiftName', '')}x{data.get('GiftCount', '')}",
                timestamp=time.time(),
                type=DanmakuType.GIFT,
                raw=data,
            )
            await self._emit(danmaku)

        # Type 1 = 进入房间
        elif msg_type == 1:
            user = data.get("User", {})
            danmaku = Danmaku(
                id=str(uuid.uuid4().hex[:8]),
                platform=data.get("Platform", "unknown"),
                user_id=str(user.get("Uid", "")),
                username=user.get("Nickname", "未知用户"),
                content="进入直播间",
                timestamp=time.time(),
                type=DanmakuType.ENTER,
                raw=data,
            )
            await self._emit(danmaku)

    # ========== 模拟弹幕（测试用）==========

    async def start_mock(self, interval: float = 3.0) -> None:
        """启动模拟弹幕"""
        if self._running:
            return
        self._running = True
        self._mock_task = asyncio.create_task(self._mock_loop(interval))
        logger.info(f"模拟弹幕已启动，间隔: {interval}s")

    async def _mock_loop(self, interval: float) -> None:
        try:
            while self._running:
                user_id, username = random.choice(_MOCK_USERS)
                content = random.choice(_MOCK_DANMAKUS)
                danmaku = Danmaku(
                    id=str(uuid.uuid4().hex[:8]),
                    platform="mock",
                    user_id=user_id,
                    username=username,
                    content=content,
                    timestamp=time.time(),
                    type=DanmakuType.CHAT,
                )
                await self._emit(danmaku)
                await asyncio.sleep(interval + random.uniform(-0.5, 0.5))
        except asyncio.CancelledError:
            pass
        finally:
            self._running = False

    # ========== 测试连接 ==========

    async def test_bilibili(self, room_id: int) -> dict:
        """测试 B站连接，返回 {success, message}"""
        try:
            sys_path_hack()
            import blivedm
        except ImportError:
            return {"success": False, "message": "blivedm 库未找到"}

        session = None
        try:
            session = aiohttp.ClientSession()
            client = blivedm.BLiveClient(room_id=room_id, session=session)
            result = await client.init_room()
            await session.close()
            if result:
                return {"success": True, "message": f"B站直播间连接成功 (room_id={room_id})"}
            else:
                return {"success": False, "message": "B站直播间连接失败，请检查房间号是否有效"}
        except Exception as e:
            if session:
                await session.close()
            return {"success": False, "message": f"B站连接失败: {str(e)}"}

    async def test_douyin(self, live_id: str) -> dict:
        """测试抖音连接，返回 {success, message}"""
        try:
            from app.services.douyin_service import DouyinDanmakuService
        except ImportError:
            return {"success": False, "message": "抖音弹幕服务未找到"}

        try:
            service = DouyinDanmakuService()
            service._live_id = live_id
            service._session = aiohttp.ClientSession()
            try:
                room_id, ttwid = await service._fetch_room_info()
                return {"success": True, "message": f"抖音直播间连接成功 (room_id={room_id})"}
            finally:
                await service._session.close()
        except Exception as e:
            return {"success": False, "message": f"抖音连接失败: {str(e)}"}

    # ========== 状态 ==========

    def get_status(self) -> dict:
        status = {
            "running": self._running,
            "bilibili": self._blive_client is not None and self._blive_client.is_running,
            "douyin": self._douyin_service is not None and self._douyin_service.running,
            "barrage_grab": self._bg_ws is not None and not self._bg_ws.closed,
            "mock": self._mock_task is not None and not self._mock_task.done(),
        }
        return status


# ========== blivedm Handler ==========

def sys_path_hack():
    """确保 vendor 目录在 Python 路径中"""
    import sys
    import os
    vendor_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "vendor")
    if vendor_dir not in sys.path:
        sys.path.insert(0, vendor_dir)


class _BLiveHandler:
    """blivedm 消息处理器 - 通过继承 BaseHandler 动态创建"""

    def __new__(cls, emit_fn):
        sys_path_hack()
        import blivedm

        class Handler(blivedm.BaseHandler):
            def _on_danmaku(self, client, message):
                danmaku = Danmaku(
                    id=str(uuid.uuid4().hex[:8]),
                    platform="bilibili",
                    user_id=str(message.uid),
                    username=message.uname,
                    content=message.msg,
                    timestamp=time.time(),
                    type=DanmakuType.CHAT,
                )
                loop = asyncio.get_event_loop()
                loop.create_task(emit_fn(danmaku))

            def _on_gift(self, client, message):
                danmaku = Danmaku(
                    id=str(uuid.uuid4().hex[:8]),
                    platform="bilibili",
                    user_id=str(message.uid),
                    username=message.uname,
                    content=f"赠送 {message.gift_name}x{message.num}",
                    timestamp=time.time(),
                    type=DanmakuType.GIFT,
                )
                loop = asyncio.get_event_loop()
                loop.create_task(emit_fn(danmaku))

            def _on_super_chat(self, client, message):
                danmaku = Danmaku(
                    id=str(uuid.uuid4().hex[:8]),
                    platform="bilibili",
                    user_id=str(message.uid),
                    username=message.uname,
                    content=f"[SC ¥{message.price}] {message.message}",
                    timestamp=time.time(),
                    type=DanmakuType.CHAT,
                )
                loop = asyncio.get_event_loop()
                loop.create_task(emit_fn(danmaku))

        return Handler()


# 全局单例
danmaku_service = DanmakuService()
