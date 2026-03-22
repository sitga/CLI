#!/usr/bin/env python3
"""
通用工具模块

功能：
- 日志记录
- 参数校验
- 通用辅助函数
"""

import logging
from pathlib import Path
from typing import Optional
from rich.console import Console
from rich.logging import RichHandler

# 初始化控制台
console = Console()

def setup_logging(
    log_level: str = "INFO",
    log_file: Optional[Path] = None
) -> logging.Logger:
    """
    设置日志记录

    参数:
        log_level: 日志级别 (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: 日志文件路径（可选）

    返回:
        配置好的日志器
    """
    # 日志级别映射
    level_map = {
        "DEBUG": logging.DEBUG,
        "INFO": logging.INFO,
        "WARNING": logging.WARNING,
        "ERROR": logging.ERROR,
        "CRITICAL": logging.CRITICAL
    }

    level = level_map.get(log_level.upper(), logging.INFO)

    # 配置根日志器
    logging.basicConfig(
        level=level,
        format="%(message)s",
        datefmt="[%X]",
        handlers=[RichHandler(
            rich_tracebacks=True,
            console=console,
            show_time=True,
            show_level=True,
            show_path=False
        )]
    )

    # 如果指定了日志文件，添加文件处理器
    if log_file:
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(level)
        file_formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )
        file_handler.setFormatter(file_formatter)
        logging.getLogger().addHandler(file_handler)

    return logging.getLogger("devkit-cli")

# 校验函数
def validate_directory(path: str) -> bool:
    """
    验证目录是否存在且可访问

    参数:
        path: 目录路径

    返回:
        bool: 验证结果
    """
    dir_path = Path(path)
    return dir_path.is_dir() and dir_path.exists()

def validate_file(path: str) -> bool:
    """
    验证文件是否存在且可访问

    参数:
        path: 文件路径

    返回:
        bool: 验证结果
    """
    file_path = Path(path)
    return file_path.is_file() and file_path.exists()

def validate_prefix(prefix: str) -> tuple[bool, str]:
    """
    验证文件名前缀是否合法

    参数:
        prefix: 文件名前缀

    返回:
        (是否合法, 错误信息)
    """
    # 检查非法字符
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        if char in prefix:
            return False, f"前缀不能包含字符: {char}"

    # 检查长度
    if len(prefix) == 0:
        return False, "前缀不能为空"

    if len(prefix) > 50:
        return False, "前缀不能超过50个字符"

    return True, ""

def format_size(size_bytes: int) -> str:
    """
    格式化文件大小显示

    参数:
        size_bytes: 字节数

    返回:
        格式化后的字符串（如 "1.5 GB"）
    """
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 ** 2:
        return f"{size_bytes / 1024:.2f} KB"
    elif size_bytes < 1024 ** 3:
        return f"{size_bytes / (1024 ** 2):.2f} MB"
    else:
        return f"{size_bytes / (1024 ** 3):.2f} GB"

def get_file_count(dir_path: Path, extension: Optional[str] = None) -> int:
    """
    获取目录下的文件数量

    参数:
        dir_path: 目录路径
        extension: 可选的文件扩展名过滤（如 .txt）

    返回:
        文件数量
    """
    count = 0
    for item in dir_path.iterdir():
        if item.is_file() and not item.name.startswith('.'):
            if extension:
                if item.suffix.lower() == extension.lower():
                    count += 1
            else:
                count += 1
    return count

def create_success_message(message: str) -> str:
    """创建成功消息"""
    return f"[green]✓ {message}[/green]"

def create_error_message(message: str) -> str:
    """创建错误消息"""
    return f"[red]✗ {message}[/red]"

def create_warning_message(message: str) -> str:
    """创建警告消息"""
    return f"[yellow]⚠ {message}[/yellow]"

def create_info_message(message: str) -> str:
    """创建信息消息"""
    return f"[cyan]ℹ {message}[/cyan]"
