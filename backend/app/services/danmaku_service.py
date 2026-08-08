"""
弹幕获取服务 - 模拟弹幕生成器 + blivedm 接入预留
"""

from __future__ import annotations

import asyncio
import logging
import random
import time
import uuid
from typing import Any, Callable, Coroutine, Optional

from app.config import get_platforms_config
from app.models.schemas import Danmaku, DanmakuType

logger = logging.getLogger("danmaku_rescue.danmaku_service")


# 模拟弹幕样本
_MOCK_USERS = [
    ("10001", "小明"),
    ("10002", "大力"),
    ("10003", "吃货"),
    ("10004", "小红"),
    ("10005", "路人甲"),
    ("10006", "买买买"),
    ("10007", "问号脸"),
    ("10008", "666号"),
]

_MOCK_DANMAKUS = [
    # 产品类
    "这个多少钱？",
    "有优惠券吗？",
    "能便宜点吗？",
    "保质期多久？",
    "这个有红色的吗？",
    "能不能包邮？",
    "什么时候发货？",
    "这个和上一个有什么区别？",
    "有小样的吗？",
    "成分是什么？",
    # 通用知识类
    "这个怎么用？",
    "有没有平替推荐？",
    "XX品牌怎么样？",
    "这个东西在哪买？",
    "适合敏感肌吗？",
    "一天用几次？",
    "和XX比哪个好？",
    "孕妇能用吗？",
    # 闲聊类
    "主播好漂亮",
    "666666",
    "哈哈哈",
    "来了来了",
    "第一次来",
    "关注了",
    "晚安",
    "大家好",
]


class DanmakuService:
    """
    弹幕获取服务。

    MVP 阶段：
    - 模拟弹幕生成器（随机生成测试弹幕）
    - 预留 blivedm 接入接口

    后续：
    - 接入 blivedm 库连接 B站直播间
    """

    def __init__(self):
        self._mock_task: Optional[asyncio.Task] = None
        self._running = False
        self._on_danmaku_callback: Optional[Callable[[Danmaku], Coroutine[Any, Any, None]]] = None
        self._blive_client: Optional[Any] = None

    @property
    def running(self) -> bool:
        return self._running

    def set_callback(self, callback: Callable[[Danmaku], Coroutine[Any, Any, None]]) -> None:
        """设置弹幕到达回调"""
        self._on_danmaku_callback = callback

    async def start_mock(self, interval: float = 3.0) -> None:
        """
        启动模拟弹幕生成器。

        Args:
            interval: 弹幕间隔（秒）
        """
        if self._running:
            logger.warning("弹幕服务已在运行中")
            return

        self._running = True
        self._mock_task = asyncio.create_task(self._mock_loop(interval))
        logger.info(f"模拟弹幕生成器已启动，间隔: {interval}s")

    async def _mock_loop(self, interval: float) -> None:
        """模拟弹幕循环"""
        try:
            while self._running:
                danmaku = self._generate_mock_danmaku()

                if self._on_danmaku_callback:
                    try:
                        await self._on_danmaku_callback(danmaku)
                    except Exception as e:
                        logger.error(f"弹幕回调处理失败: {e}")

                await asyncio.sleep(interval + random.uniform(-0.5, 0.5))
        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.error(f"模拟弹幕循环异常: {e}")
        finally:
            self._running = False

    def _generate_mock_danmaku(self) -> Danmaku:
        """生成一条模拟弹幕"""
        user_id, username = random.choice(_MOCK_USERS)
        content = random.choice(_MOCK_DANMAKUS)

        return Danmaku(
            id=str(uuid.uuid4())[:8],
            platform="bilibili",
            user_id=user_id,
            username=username,
            content=content,
            timestamp=time.time(),
            type=DanmakuType.CHAT,
        )

    async def stop(self) -> None:
        """停止弹幕服务"""
        self._running = False

        if self._mock_task:
            self._mock_task.cancel()
            try:
                await self._mock_task
            except asyncio.CancelledError:
                pass
            self._mock_task = None

        # 断开 blivedm
        if self._blive_client:
            try:
                self._blive_client.stop()
            except Exception:
                pass
            self._blive_client = None

        logger.info("弹幕服务已停止")

    async def start_blivedm(self, room_id: int) -> bool:
        """
        启动 blivedm 连接 B站直播间（预留接口）。

        Args:
            room_id: B站直播间号

        Returns:
            是否成功启动
        """
        try:
            from blivedm import BLiveClient
        except ImportError:
            logger.warning("blivedm 库未安装，无法连接 B站直播间。"
                           "请将 blivedm 目录加入 PYTHONPATH 或 pip install blivedm")
            return False

        try:
            self._blive_client = BLiveClient(room_id=room_id)

            # 动态创建 handler（避免 import 时 blivedm 不存在）
            handler = _make_blive_handler(self._on_danmaku_callback)
            self._blive_client.set_handler(handler)

            self._blive_client.start()
            self._running = True
            logger.info(f"已连接 B站直播间: room_id={room_id}")
            return True

        except Exception as e:
            logger.error(f"连接 B站直播间失败: {e}")
            return False


def _make_blive_handler(callback: Optional[Callable[[Danmaku], Coroutine[Any, Any, None]]]):
    """
    动态创建 blivedm 消息处理器。
    将 blivedm 弹幕消息转换为内部 Danmaku 格式。
    """
    try:
        import blivedm

        class BLiveHandler(blivedm.BaseHandler):
            def _on_danmaku(self, client, message):
                if not callback:
                    return

                danmaku = Danmaku(
                    id=str(uuid.uuid4())[:8],
                    platform="bilibili",
                    user_id=str(message.uid),
                    username=message.uname,
                    content=message.msg,
                    timestamp=time.time(),
                    type=DanmakuType.CHAT,
                    raw={
                        "admin": message.admin,
                        "privilege_type": getattr(message, "privilege_type", 0),
                    },
                )

                # handler 中不应阻塞，使用 create_task
                loop = asyncio.get_event_loop()
                loop.create_task(callback(danmaku))

        return BLiveHandler()

    except ImportError:
        logger.error("blivedm 库未安装")
        return None


# 全局单例
danmaku_service = DanmakuService()
