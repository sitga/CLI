"""
日志模块
提供彩色日志输出功能
"""

import logging
import sys
from pathlib import Path
from typing import Optional
from rich.console import Console
from rich.logging import RichHandler


_console = Console()
_logger: Optional[logging.Logger] = None


def setup_logger(
    name: str = "devkit-cli",
    level: int = logging.INFO,
    log_file: Optional[Path] = None
) -> logging.Logger:
    """
    设置并返回日志记录器
    
    Args:
        name: 日志记录器名称
        level: 日志级别
        log_file: 可选的日志文件路径
    
    Returns:
        配置好的日志记录器
    """
    global _logger
    
    _logger = logging.getLogger(name)
    _logger.setLevel(level)
    
    _logger.handlers.clear()
    
    console_handler = RichHandler(
        console=_console,
        show_time=True,
        show_path=False,
        rich_tracebacks=True,
        markup=True
    )
    console_handler.setLevel(level)
    _logger.addHandler(console_handler)
    
    if log_file:
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setLevel(level)
        file_formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )
        file_handler.setFormatter(file_formatter)
        _logger.addHandler(file_handler)
    
    return _logger


def get_logger() -> logging.Logger:
    """
    获取已配置的日志记录器
    
    Returns:
        日志记录器实例
    """
    global _logger
    if _logger is None:
        _logger = setup_logger()
    return _logger


def log_info(message: str) -> None:
    """记录信息级别日志"""
    get_logger().info(message)


def log_warning(message: str) -> None:
    """记录警告级别日志"""
    get_logger().warning(message)


def log_error(message: str) -> None:
    """记录错误级别日志"""
    get_logger().error(message)


def log_success(message: str) -> None:
    """记录成功信息（使用 info 级别）"""
    get_logger().info(f"[green]✓[/green] {message}")


def console_print(message: str, style: Optional[str] = None) -> None:
    """
    使用 Rich 控制台打印消息
    
    Args:
        message: 要打印的消息
        style: 可选的样式字符串
    """
    if style:
        _console.print(message, style=style)
    else:
        _console.print(message)


def console_print_error(message: str) -> None:
    """打印错误消息"""
    _console.print(f"[red]✗[/red] {message}", style="red")


def console_print_success(message: str) -> None:
    """打印成功消息"""
    _console.print(f"[green]✓[/green] {message}", style="green")


def console_print_warning(message: str) -> None:
    """打印警告消息"""
    _console.print(f"[yellow]![/yellow] {message}", style="yellow")


def console_print_info(message: str) -> None:
    """打印信息消息"""
    _console.print(f"[blue]ℹ[/blue] {message}", style="blue")
