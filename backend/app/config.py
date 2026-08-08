"""
配置管理模块 - 读取和热加载 config/settings.yaml
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import yaml

logger = logging.getLogger("danmaku_rescue.config")

# 配置文件路径：项目本体/config/settings.yaml
_CONFIG_DIR = Path(__file__).resolve().parent.parent.parent / "config"
_CONFIG_PATH = _CONFIG_DIR / "settings.yaml"

_config_cache: dict[str, Any] | None = None


def _find_config_path() -> Path:
    """查找配置文件，支持多种位置"""
    # 优先级：环境变量 > 项目本体/config > 同目录
    import os

    env_path = os.environ.get("DANMAKU_RESCUE_CONFIG")
    if env_path:
        p = Path(env_path)
        if p.is_file():
            return p

    # 项目本体/config/settings.yaml
    if _CONFIG_PATH.is_file():
        return _CONFIG_PATH

    # 回退：backend 同级 config 目录
    fallback = Path(__file__).resolve().parent.parent / "config" / "settings.yaml"
    if fallback.is_file():
        return fallback

    raise FileNotFoundError(
        f"找不到配置文件 settings.yaml，已尝试：\n"
        f"  - {env_path or '(未设置 DANMAKU_RESCUE_CONFIG)'}\n"
        f"  - {_CONFIG_PATH}\n"
        f"  - {fallback}"
    )


def load_config(reload: bool = False) -> dict[str, Any]:
    """
    加载配置文件，返回完整配置字典。
    reload=True 时强制重新读取文件。
    """
    global _config_cache

    if _config_cache is not None and not reload:
        return _config_cache

    config_path = _find_config_path()
    logger.info(f"加载配置文件: {config_path}")

    with open(config_path, "r", encoding="utf-8") as f:
        _config_cache = yaml.safe_load(f) or {}

    return _config_cache


def get_config() -> dict[str, Any]:
    """获取配置（使用缓存）"""
    if _config_cache is None:
        return load_config()
    return _config_cache


def reload_config() -> dict[str, Any]:
    """强制重新加载配置"""
    return load_config(reload=True)


def get_section(section: str) -> dict[str, Any]:
    """获取配置的某个顶层段落"""
    cfg = get_config()
    return cfg.get(section, {})


def get_nested(key_path: str, default: Any = None) -> Any:
    """
    获取嵌套配置值，用 . 分隔路径。
    例: get_nested("llm.api_key") → config["llm"]["api_key"]
    """
    cfg = get_config()
    keys = key_path.split(".")
    val = cfg
    for k in keys:
        if isinstance(val, dict):
            val = val.get(k)
        else:
            return default
        if val is None:
            return default
    return val


def update_config(section: str, updates: dict[str, Any]) -> dict[str, Any]:
    """
    更新配置并写入文件。
    只更新指定 section 下的字段。
    """
    cfg = get_config()
    if section not in cfg:
        cfg[section] = {}
    cfg[section].update(updates)

    config_path = _find_config_path()
    with open(config_path, "w", encoding="utf-8") as f:
        yaml.dump(cfg, f, allow_unicode=True, default_flow_style=False, sort_keys=False)

    logger.info(f"配置已更新并保存: {section}")
    return cfg


# === 快捷访问 ===

def get_llm_config() -> dict[str, Any]:
    return get_section("llm")


def get_intent_config() -> dict[str, Any]:
    return get_section("intent")


def get_rag_config() -> dict[str, Any]:
    return get_section("rag")


def get_search_config() -> dict[str, Any]:
    return get_section("search")


def get_reply_config() -> dict[str, Any]:
    return get_section("reply")


def get_platforms_config() -> dict[str, Any]:
    return get_section("platforms")


def get_websocket_config() -> dict[str, Any]:
    return get_section("websocket")


def get_server_config() -> dict[str, Any]:
    return get_section("server")
