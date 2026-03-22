"""
系统信息子命令
查看本机系统信息（CPU、内存、磁盘、系统版本）
"""

import platform
import shutil
from typing import Optional
import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from ..utils.logger import get_logger, console_print_success

app = typer.Typer(
    name="info",
    help="查看本机系统信息（CPU、内存、磁盘、系统版本）"
)
console = Console()


def get_cpu_info() -> dict:
    """
    获取 CPU 信息
    
    Returns:
        包含 CPU 信息的字典
    """
    info = {
        "处理器": platform.processor() or "未知",
        "架构": platform.machine(),
        "核心数": str(__import__("os").cpu_count() or "未知")
    }
    return info


def get_memory_info() -> dict:
    """
    获取内存信息
    
    Returns:
        包含内存信息的字典
    """
    try:
        import psutil
        mem = psutil.virtual_memory()
        total_gb = mem.total / (1024 ** 3)
        available_gb = mem.available / (1024 ** 3)
        used_gb = mem.used / (1024 ** 3)
        percent = mem.percent
        
        info = {
            "总内存": f"{total_gb:.2f} GB",
            "已使用": f"{used_gb:.2f} GB",
            "可用": f"{available_gb:.2f} GB",
            "使用率": f"{percent}%"
        }
    except ImportError:
        info = {
            "总内存": "需要安装 psutil",
            "已使用": "-",
            "可用": "-",
            "使用率": "-"
        }
    return info


def get_disk_info() -> list:
    """
    获取磁盘信息
    
    Returns:
        包含各磁盘信息的列表
    """
    disks = []
    try:
        import psutil
        partitions = psutil.disk_partitions()
        for partition in partitions:
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                total_gb = usage.total / (1024 ** 3)
                used_gb = usage.used / (1024 ** 3)
                free_gb = usage.free / (1024 ** 3)
                disks.append({
                    "挂载点": partition.mountpoint,
                    "文件系统": partition.fstype,
                    "总大小": f"{total_gb:.2f} GB",
                    "已使用": f"{used_gb:.2f} GB",
                    "可用": f"{free_gb:.2f} GB",
                    "使用率": f"{usage.percent}%"
                })
            except (PermissionError, OSError):
                continue
    except ImportError:
        disks.append({
            "挂载点": "-",
            "文件系统": "需要安装 psutil",
            "总大小": "-",
            "已使用": "-",
            "可用": "-",
            "使用率": "-"
        })
    return disks


def get_system_info() -> dict:
    """
    获取系统版本信息
    
    Returns:
        包含系统版本信息的字典
    """
    info = {
        "系统": platform.system(),
        "版本": platform.version(),
        "发行版本": platform.release(),
        "主机名": platform.node(),
        "Python 版本": platform.python_version()
    }
    return info


@app.callback(invoke_without_command=True)
def show_info(
    cpu: bool = typer.Option(
        False,
        "--cpu", "-c",
        help="仅显示 CPU 信息"
    ),
    memory: bool = typer.Option(
        False,
        "--memory", "-m",
        help="仅显示内存信息"
    ),
    disk: bool = typer.Option(
        False,
        "--disk", "-d",
        help="仅显示磁盘信息"
    ),
    system: bool = typer.Option(
        False,
        "--system", "-s",
        help="仅显示系统信息"
    )
):
    """
    查看本机系统信息
    
    默认显示所有信息，可使用选项查看特定信息。
    
    示例:
        devkit info           显示所有系统信息
        devkit info --cpu     仅显示 CPU 信息
        devkit info -m        仅显示内存信息
    """
    logger = get_logger()
    logger.info("正在获取系统信息...")
    
    show_all = not (cpu or memory or disk or system)
    
    if show_all or cpu:
        _display_cpu_info()
    
    if show_all or memory:
        _display_memory_info()
    
    if show_all or disk:
        _display_disk_info()
    
    if show_all or system:
        _display_system_info()
    
    console_print_success("系统信息获取完成")


def _display_cpu_info() -> None:
    """显示 CPU 信息表格"""
    cpu_info = get_cpu_info()
    
    table = Table(
        title="[bold cyan]CPU 信息[/bold cyan]",
        show_header=True,
        header_style="bold magenta"
    )
    table.add_column("项目", style="cyan", width=15)
    table.add_column("信息", style="green")
    
    for key, value in cpu_info.items():
        table.add_row(key, value)
    
    console.print()
    console.print(table)


def _display_memory_info() -> None:
    """显示内存信息表格"""
    mem_info = get_memory_info()
    
    table = Table(
        title="[bold cyan]内存信息[/bold cyan]",
        show_header=True,
        header_style="bold magenta"
    )
    table.add_column("项目", style="cyan", width=15)
    table.add_column("信息", style="green")
    
    for key, value in mem_info.items():
        table.add_row(key, value)
    
    console.print()
    console.print(table)


def _display_disk_info() -> None:
    """显示磁盘信息表格"""
    disks = get_disk_info()
    
    table = Table(
        title="[bold cyan]磁盘信息[/bold cyan]",
        show_header=True,
        header_style="bold magenta"
    )
    table.add_column("挂载点", style="cyan", width=12)
    table.add_column("文件系统", style="yellow", width=10)
    table.add_column("总大小", style="green", width=12)
    table.add_column("已使用", style="blue", width=12)
    table.add_column("可用", style="magenta", width=12)
    table.add_column("使用率", style="red", width=10)
    
    for disk in disks:
        table.add_row(
            disk["挂载点"],
            disk["文件系统"],
            disk["总大小"],
            disk["已使用"],
            disk["可用"],
            disk["使用率"]
        )
    
    console.print()
    console.print(table)


def _display_system_info() -> None:
    """显示系统信息表格"""
    sys_info = get_system_info()
    
    table = Table(
        title="[bold cyan]系统信息[/bold cyan]",
        show_header=True,
        header_style="bold magenta"
    )
    table.add_column("项目", style="cyan", width=15)
    table.add_column("信息", style="green")
    
    for key, value in sys_info.items():
        table.add_row(key, value)
    
    console.print()
    console.print(table)
