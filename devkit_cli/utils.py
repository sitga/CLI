# -*- coding: utf-8 -*-
"""
通用工具模块

提供日志记录、控制台输出、格式化等通用功能。
"""

import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

from rich.console import Console
from rich.logging import RichHandler
from rich.panel import Panel
from rich.text import Text

# 全局控制台实例
console = Console()

# 日志文件路径
LOG_DIR = Path.home() / ".devkit-cli"
LOG_FILE = LOG_DIR / "devkit.log"


def setup_logging(verbose: bool = False) -> logging.Logger:
    """
    配置日志记录

    Args:
        verbose: 是否启用详细日志模式

    Returns:
        配置好的日志记录器
    """
    # 确保日志目录存在
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    # 日志级别
    level = logging.DEBUG if verbose else logging.INFO

    # 配置根日志记录器
    logging.basicConfig(
        level=level,
        format="%(message)s",
        datefmt="[%X]",
        handlers=[
            # Rich 控制台处理器（彩色输出）
            RichHandler(
                console=console,
                rich_tracebacks=True,
                show_time=True,
                show_path=verbose,
            ),
            # 文件处理器（持久化记录）
            logging.FileHandler(LOG_FILE, encoding="utf-8"),
        ],
    )

    logger = logging.getLogger("devkit")
    logger.debug(f"日志系统初始化完成，日志文件: {LOG_FILE}")
    return logger


def print_success(message: str, title: Optional[str] = None) -> None:
    """
    打印成功消息

    Args:
        message: 消息内容
        title: 可选的标题
    """
    panel = Panel(
        Text(message, style="green"),
        title=title or "✓ 成功",
        border_style="green",
    )
    console.print(panel)


def print_error(message: str, title: Optional[str] = None) -> None:
    """
    打印错误消息

    Args:
        message: 消息内容
        title: 可选的标题
    """
    panel = Panel(
        Text(message, style="red"),
        title=title or "✗ 错误",
        border_style="red",
    )
    console.print(panel)


def print_warning(message: str, title: Optional[str] = None) -> None:
    """
    打印警告消息

    Args:
        message: 消息内容
        title: 可选的标题
    """
    panel = Panel(
        Text(message, style="yellow"),
        title=title or "⚠ 警告",
        border_style="yellow",
    )
    console.print(panel)


def print_info(message: str, title: Optional[str] = None) -> None:
    """
    打印信息消息

    Args:
        message: 消息内容
        title: 可选的标题
    """
    panel = Panel(
        Text(message, style="blue"),
        title=title or "ℹ 信息",
        border_style="blue",
    )
    console.print(panel)


def format_bytes(size_bytes: float) -> str:
    """
    将字节数格式化为人类可读的字符串

    Args:
        size_bytes: 字节数

    Returns:
        格式化后的字符串（如：1.5 GB）
    """
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if abs(size_bytes) < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} PB"


def format_timestamp(timestamp: Optional[float] = None) -> str:
    """
    格式化时间戳为可读字符串

    Args:
        timestamp: Unix 时间戳，默认为当前时间

    Returns:
        格式化后的时间字符串
    """
    if timestamp is None:
        timestamp = datetime.now().timestamp()
    dt = datetime.fromtimestamp(timestamp)
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def validate_path(path_str: str, must_exist: bool = False) -> Path:
    """
    验证并转换路径字符串为 Path 对象

    Args:
        path_str: 路径字符串
        must_exist: 是否要求路径必须存在

    Returns:
        Path 对象

    Raises:
        ValueError: 路径无效或不存在时
    """
    try:
        path = Path(path_str).expanduser().resolve()
        if must_exist and not path.exists():
            raise ValueError(f"路径不存在: {path}")
        return path
    except Exception as e:
        raise ValueError(f"无效的路径: {path_str}") from e


def get_data_dir() -> Path:
    """
    获取数据存储目录

    Returns:
        数据目录路径
    """
    data_dir = Path.home() / ".devkit-cli" / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir
