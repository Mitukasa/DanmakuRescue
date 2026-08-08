"""
抖音直播弹幕服务 - 基于 DySpider 协议实现
"""

from __future__ import annotations

import asyncio
import gzip
import json
import logging
import re
import time
import uuid
from typing import Any, Callable, Coroutine, Optional
from urllib.parse import unquote_plus

import aiohttp

from app.models.schemas import Danmaku, DanmakuType

logger = logging.getLogger("danmaku_rescue.douyin_service")


class DouyinDanmakuService:
    """
    抖音直播弹幕服务

    核心逻辑：
    1. HTTP 请求直播间页面，获取 room_id 和 ttwid
    2. 连接 WebSocket
    3. 解析 protobuf 弹幕消息
    """

    def __init__(self):
        self._task: Optional[asyncio.Task] = None
        self._session: Optional[aiohttp.ClientSession] = None
        self._ws: Optional[aiohttp.ClientWebSocketResponse] = None
        self._running = False
        self._callback: Optional[Callable[[Danmaku], Coroutine[Any, Any, None]]] = None
        self._room_id: Optional[str] = None
        self._live_id: Optional[str] = None

    @property
    def running(self) -> bool:
        return self._running

    def set_callback(self, callback: Callable[[Danmaku], Coroutine[Any, Any, None]]) -> None:
        """设置弹幕到达回调"""
        self._callback = callback

    async def start(self, live_id: str) -> bool:
        """
        启动抖音弹幕服务

        Args:
            live_id: 抖音直播间 ID（如 "80017709309"）
        """
        if self._running:
            logger.warning("抖音弹幕服务已在运行")
            return False

        self._live_id = live_id

        try:
            self._session = aiohttp.ClientSession()

            # 获取直播间信息
            room_id, ttwid = await self._fetch_room_info()
            self._room_id = room_id

            logger.info(f"抖音直播间信息: room_id={room_id}, ttwid={ttwid[:20]}...")

            # 启动 WebSocket 连接
            self._running = True
            self._task = asyncio.create_task(self._ws_loop(room_id, ttwid))

            return True

        except Exception as e:
            logger.error(f"启动抖音弹幕失败: {e}")
            await self.stop()
            return False

    async def stop(self) -> None:
        """停止弹幕服务"""
        self._running = False

        if self._ws:
            await self._ws.close()
            self._ws = None

        if self._session:
            await self._session.close()
            self._session = None

        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
            self._task = None

        logger.info("抖音弹幕服务已停止")

    async def _fetch_room_info(self) -> tuple[str, str]:
        """获取直播间 room_id 和 ttwid"""
        url = f"https://live.douyin.com/{self._live_id}"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        }
        cookies = {
            "__ac_nonce": "063abcffa00ed8507d599",  # 任意值
        }

        async with self._session.get(url, headers=headers, cookies=cookies) as resp:
            text = await resp.text()
            ttwid = resp.cookies.get("ttwid", "").value

        # 从页面提取 room_id
        match = re.search(r'<script id="RENDER_DATA" type="application/json">(.*?)</script>', text)
        if not match:
            raise ValueError("无法从页面提取 RENDER_DATA")

        data_string = match.group(1)
        data_dict = json.loads(unquote_plus(data_string))

        room_id = data_dict['app']['initialState']['roomStore']['roomInfo']['roomId']
        return room_id, ttwid

    def _build_wss_url(self, room_id: str) -> str:
        """构建 WebSocket URL"""
        return (
            f"wss://webcast3-ws-web-lq.douyin.com/webcast/im/push/v2/?"
            f"app_name=douyin_web&version_code=180800&webcast_sdk_version=1.3.0"
            f"&update_version_code=1.3.0&compress=gzip"
            f"&internal_ext=internal_src:dim|wss_push_room_id:{room_id}"
            f"|wss_push_did:7140459943756301854"
            f"|dim_log_id:202302262321404283BF425CD3004243D4"
            f"|fetch_time:{int(time.time() * 1000)}|seq:1|wss_info:0-0-0-0"
            f"|wrds_kvs:&cursor=r-1_d-1_u-1_h-1_t-1"
            f"&host=https://live.douyin.com&aid=6383&live_id=1"
            f"&did_rule=3&debug=false&endpoint=live_pc&support_wrds=1"
            f"&im_path=/webcast/im/fetch/&user_unique_id=7140459943756301854"
            f"&device_platform=web&cookie_enabled=true"
            f"&screen_width=1920&screen_height=1080"
            f"&browser_language=zh-CN&browser_platform=Win32"
            f"&browser_name=Mozilla&browser_version=5.0"
            f"&browser_online=true&tz_name=Asia/Shanghai"
            f"&identity=audience&room_id={room_id}"
            f"&heartbeatDuration=0"
        )

    async def _ws_loop(self, room_id: str, ttwid: str) -> None:
        """WebSocket 连接循环"""
        from douyin.douyin_pb2 import PushFrame, Response, ChatMessage

        wss_url = self._build_wss_url(room_id)
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        }
        cookies = {"ttwid": ttwid}

        while self._running:
            try:
                async with self._session.ws_connect(
                    wss_url,
                    headers=headers,
                    cookies=cookies,
                ) as ws:
                    self._ws = ws
                    logger.info(f"抖音 WebSocket 已连接: room_id={room_id}")

                    async for msg in ws:
                        if not self._running:
                            break

                        if msg.type == aiohttp.WSMsgType.BINARY:
                            await self._handle_message(ws, msg.data, PushFrame, Response, ChatMessage)
                        elif msg.type == aiohttp.WSMsgType.ERROR:
                            logger.error(f"抖音 WS 错误: {ws.exception()}")
                            break
                        elif msg.type == aiohttp.WSMsgType.CLOSED:
                            break

            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"抖音 WebSocket 异常: {e}")
                if self._running:
                    logger.info("5秒后重连...")
                    await asyncio.sleep(5)

        self._ws = None

    async def _handle_message(self, ws, data: bytes, PushFrame, Response, ChatMessage) -> None:
        """处理 WebSocket 消息"""
        try:
            # 解析 PushFrame
            frame = PushFrame()
            frame.ParseFromString(data)

            # gzip 解压 payload
            origin_bytes = gzip.decompress(frame.payload)

            # 解析 Response
            response = Response()
            response.ParseFromString(origin_bytes)

            # 发送 ACK
            if response.needAck:
                ack = PushFrame()
                ack.payloadType = "ack"
                ack.payload = response.internalExt.encode('utf-8')
                ack.logId = frame.logId
                await ws.send_bytes(ack.SerializeToString())

            # 处理消息
            for item in response.messagesList:
                await self._process_message(item, ChatMessage)

        except Exception as e:
            logger.debug(f"解析抖音消息失败: {e}")

    async def _process_message(self, item, ChatMessage) -> None:
        """处理单条消息"""
        method = item.method

        if method == "WebcastChatMessage":
            # 弹幕消息
            message = ChatMessage()
            message.ParseFromString(item.payload)

            if not message.content:
                return

            danmaku = Danmaku(
                id=str(uuid.uuid4().hex[:8]),
                platform="douyin",
                user_id=str(message.user.id),
                username=message.user.nickName,
                content=message.content,
                timestamp=time.time(),
                type=DanmakuType.CHAT,
            )

            if self._callback:
                await self._callback(danmaku)

        elif method == "WebcastGiftMessage":
            # 礼物消息（简化处理）
            pass

        elif method == "WebcastMemberMessage":
            # 进入房间消息
            pass


# 全局实例
douyin_service = DouyinDanmakuService()
