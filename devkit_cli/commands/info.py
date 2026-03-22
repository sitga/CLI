# -*- coding: utf-8 -*-
"""
系统信息命令模块

提供查看本机系统信息的功能，包括 CPU、内存、磁盘和系统版本等。
"""

import platform
import socket
from typing import Optional

import psutil
import typer
from rich.columns import Columns
from rich.panel import Panel
from rich.table import Table
from rich.tree import Tree

from devkit_cli.utils import console, format_bytes, print_error

# 创建命令应用
app = typer.Typer(help="查看系统信息", name="info")


def get_cpu_info() -> dict:
    """
    获取 CPU 信息

    Returns:
        包含 CPU 相关信息的字典
    """
    cpu_info = {
        "物理核心数": psutil.cpu_count(logical=False),
        "逻辑核心数": psutil.cpu_count(logical=True),
        "当前频率": f"{psutil.cpu_freq().current:.0f} MHz" if psutil.cpu_freq() else "N/A",
        "最大频率": f"{psutil.cpu_freq().max:.0f} MHz" if psutil.cpu_freq() else "N/A",
        "使用率": f"{psutil.cpu_percent(interval=0.1)}%",
    }

    # 获取每个核心的使用率
    per_cpu = psutil.cpu_percent(interval=0.1, percpu=True)
    cpu_info["各核心使用率"] = [f"{x}%" for x in per_cpu]

    return cpu_info


def get_memory_info() -> dict:
    """
    获取内存信息

    Returns:
        包含内存相关信息的字典
    """
    vm = psutil.virtual_memory()
    return {
        "总内存": format_bytes(vm.total),
        "可用内存": format_bytes(vm.available),
        "已用内存": format_bytes(vm.used),
        "使用率": f"{vm.percent}%",
    }


def get_disk_info() -> list:
    """
    获取磁盘信息

    Returns:
        包含各分区信息的列表
    """
    partitions = []
    for part in psutil.disk_partitions(all=False):
        try:
            usage = psutil.disk_usage(part.mountpoint)
            partitions.append({
                "设备": part.device,
                "挂载点": part.mountpoint,
                "文件系统": part.fstype,
                "总容量": format_bytes(usage.total),
                "已用空间": format_bytes(usage.used),
                "可用空间": format_bytes(usage.free),
                "使用率": f"{usage.percent}%",
            })
        except PermissionError:
            # 跳过无法访问的分区
            continue
    return partitions


def get_system_info() -> dict:
    """
    获取系统信息

    Returns:
        包含系统相关信息的字典
    """
    return {
        "操作系统": platform.system(),
        "系统版本": platform.version(),
        "发行版": platform.release(),
        "机器类型": platform.machine(),
        "处理器架构": platform.processor(),
        "主机名": socket.gethostname(),
        "Python 版本": platform.python_version(),
    }


def create_cpu_table() -> Table:
    """
    创建 CPU 信息表格

    Returns:
        格式化的 Rich Table
    """
    table = Table(title="🖥️  CPU 信息", show_header=True, header_style="bold cyan")
    table.add_column("属性", style="cyan")
    table.add_column("值", style="green")

    cpu_info = get_cpu_info()
    for key, value in cpu_info.items():
        if key == "各核心使用率":
            # 格式化核心使用率显示
            cores_str = ", ".join(value[:4])
            if len(value) > 4:
                cores_str += f" ... (共 {len(value)} 核)"
            table.add_row(key, cores_str)
        else:
            table.add_row(key, str(value))

    return table


def create_memory_table() -> Table:
    """
    创建内存信息表格

    Returns:
        格式化的 Rich Table
    """
    table = Table(title="💾  内存信息", show_header=True, header_style="bold magenta")
    table.add_column("属性", style="magenta")
    table.add_column("值", style="green")

    mem_info = get_memory_info()
    for key, value in mem_info.items():
        table.add_row(key, value)

    return table


def create_disk_table() -> Table:
    """
    创建磁盘信息表格

    Returns:
        格式化的 Rich Table
    """
    table = Table(title="💿  磁盘信息", show_header=True, header_style="bold yellow")
    table.add_column("设备", style="yellow")
    table.add_column("挂载点", style="cyan")
    table.add_column("文件系统", style="blue")
    table.add_column("总容量", style="green")
    table.add_column("已用空间", style="red")
    table.add_column("可用空间", style="green")
    table.add_column("使用率", style="red")

    disk_info = get_disk_info()
    for part in disk_info:
        table.add_row(
            part["设备"],
            part["挂载点"],
            part["文件系统"],
            part["总容量"],
            part["已用空间"],
            part["可用空间"],
            part["使用率"],
        )

    return table


def create_system_table() -> Table:
    """
    创建系统信息表格

    Returns:
        格式化的 Rich Table
    """
    table = Table(title="🖥️  系统信息", show_header=True, header_style="bold blue")
    table.add_column("属性", style="blue")
    table.add_column("值", style="green")

    sys_info = get_system_info()
    for key, value in sys_info.items():
        table.add_row(key, value)

    return table


@app.callback(invoke_without_command=True)
def info_main(
    ctx: typer.Context,
    cpu: bool = typer.Option(False, "--cpu", "-c", help="仅显示 CPU 信息"),
    memory: bool = typer.Option(False, "--memory", "-m", help="仅显示内存信息"),
    disk: bool = typer.Option(False, "--disk", "-d", help="仅显示磁盘信息"),
    system: bool = typer.Option(False, "--system", "-s", help="仅显示系统信息"),
):
    """
    查看本机系统信息

    默认显示所有系统信息，可使用选项筛选特定类型的信息。
    """
    # 如果没有指定任何筛选选项，则显示所有信息
    show_all = not any([cpu, memory, disk, system])

    try:
        tables = []

        if show_all or system:
            tables.append(create_system_table())

        if show_all or cpu:
            tables.append(create_cpu_table())

        if show_all or memory:
            tables.append(create_memory_table())

        if show_all or disk:
            tables.append(create_disk_table())

        # 使用 Columns 布局显示表格
        if len(tables) == 1:
            console.print(tables[0])
        else:
            # 垂直排列多个表格
            for table in tables:
                console.print(table)
                console.print()  # 空行分隔

    except Exception as e:
        print_error(f"获取系统信息失败: {e}")
        raise typer.Exit(1)
