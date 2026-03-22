#!/usr/bin/env python3
"""
info 子命令 - 查看本机系统信息

功能：
- CPU信息（核心数、使用率）
- 内存信息（总量、使用率）
- 磁盘信息（总量、使用率）
- 系统版本（OS版本、Python版本）

输出：彩色表格展示
"""

import typer
import platform
import psutil
from rich.console import Console
from rich.table import Table
from rich.progress import BarColumn, Progress

# 初始化控制台
console = Console()

def register(app: typer.Typer):
    """注册子命令到主应用"""
    @app.command(
        name="info",
        help="查看本机系统信息（CPU、内存、磁盘、系统版本）",
        rich_help_panel="系统工具"
    )
    def info_command():
        """
        查看本机系统信息，包括CPU、内存、磁盘和系统版本。
        以彩色表格形式展示各项指标。
        """
        # 创建主表格
        main_table = Table(
            title="📊 系统信息概览",
            title_style="bold blue",
            show_header=True,
            header_style="bold magenta",
            expand=True
        )

        main_table.add_column("类别", style="cyan", width=12)
        main_table.add_column("详情", style="green")

        # 1. 系统基本信息
        system_info = get_system_info()
        main_table.add_row(
            "💻 系统",
            f"操作系统: {system_info['os']}\n"
            f"版本: {system_info['version']}\n"
            f"架构: {system_info['architecture']}\n"
            f"主机名: {system_info['hostname']}"
        )

        # 2. CPU信息
        cpu_info = get_cpu_info()
        main_table.add_row(
            "🔧 CPU",
            f"物理核心: {cpu_info['physical_cores']}\n"
            f"逻辑核心: {cpu_info['logical_cores']}\n"
            f"当前频率: {cpu_info['freq']:.2f} MHz\n"
            f"使用率: {cpu_info['usage']:.1f}%"
        )

        # 3. 内存信息
        mem_info = get_memory_info()
        mem_progress = create_progress_bar(mem_info['usage'])
        main_table.add_row(
            "🧠 内存",
            f"总容量: {mem_info['total']:.2f} GB\n"
            f"已使用: {mem_info['used']:.2f} GB\n"
            f"可用: {mem_info['available']:.2f} GB\n"
            f"使用率: {mem_progress}"
        )

        # 4. 磁盘信息
        disk_info = get_disk_info()
        disk_progress = create_progress_bar(disk_info['usage'])
        main_table.add_row(
            "💾 磁盘",
            f"总容量: {disk_info['total']:.2f} GB\n"
            f"已使用: {disk_info['used']:.2f} GB\n"
            f"可用: {disk_info['free']:.2f} GB\n"
            f"使用率: {disk_progress}"
        )

        # 5. Python信息
        python_info = get_python_info()
        main_table.add_row(
            "🐍 Python",
            f"版本: {python_info['version']}\n"
            f"路径: {python_info['path']}\n"
            f"执行文件: {python_info['executable']}"
        )

        console.print(main_table)

def get_system_info() -> dict:
    """获取系统基本信息"""
    return {
        "os": platform.system(),
        "version": platform.version(),
        "architecture": platform.machine(),
        "hostname": platform.node()
    }

def get_cpu_info() -> dict:
    """获取CPU信息"""
    cpu_freq = psutil.cpu_freq()
    return {
        "physical_cores": psutil.cpu_count(logical=False),
        "logical_cores": psutil.cpu_count(logical=True),
        "freq": cpu_freq.current if cpu_freq else 0,
        "usage": psutil.cpu_percent(interval=1)
    }

def get_memory_info() -> dict:
    """获取内存信息"""
    mem = psutil.virtual_memory()
    gb = 1024 ** 3  # 转换为GB
    return {
        "total": mem.total / gb,
        "used": mem.used / gb,
        "available": mem.available / gb,
        "usage": mem.percent
    }

def get_disk_info() -> dict:
    """获取磁盘信息（根分区）"""
    disk = psutil.disk_usage('/')
    gb = 1024 ** 3  # 转换为GB
    return {
        "total": disk.total / gb,
        "used": disk.used / gb,
        "free": disk.free / gb,
        "usage": disk.percent
    }

def get_python_info() -> dict:
    """获取Python信息"""
    import sys
    return {
        "version": sys.version,
        "path": sys.prefix,
        "executable": sys.executable
    }

def create_progress_bar(percentage: float) -> str:
    """创建彩色进度条"""
    if percentage < 50:
        color = "green"
    elif percentage < 80:
        color = "yellow"
    else:
        color = "red"
    
    filled = int(percentage / 5)
    empty = 20 - filled
    bar = f"[{color}]{'█' * filled}{'░' * empty}[/{color}] {percentage:.1f}%"
    return bar
