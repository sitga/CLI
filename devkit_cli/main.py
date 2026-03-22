# -*- coding: utf-8 -*-
"""
DevKit CLI 主入口模块

整合所有子命令，提供统一的命令行入口。
"""

import sys
from pathlib import Path
from typing import Optional

import typer
from rich import box
from rich.panel import Panel
from rich.text import Text

from devkit_cli import __version__
from devkit_cli.commands import file, info, todo
from devkit_cli.utils import console, print_error, setup_logging

# 创建主应用
app = typer.Typer(
    name="devkit",
    help="开发者工具箱 - 提供系统信息、文件操作和任务管理功能",
    add_completion=True,
    rich_markup_mode="rich",
)

# 添加子命令
app.add_typer(info.app)
app.add_typer(file.app)
app.add_typer(todo.app)


def print_banner():
    """打印程序横幅"""
    banner_text = Text()
    banner_text.append("╔═══════════════════════════════════╗\n", style="cyan")
    banner_text.append("║     ", style="cyan")
    banner_text.append("DevKit CLI", style="bold yellow")
    banner_text.append(" - 开发者工具箱     ║\n", style="cyan")
    banner_text.append("╚═══════════════════════════════════╝", style="cyan")
    console.print(banner_text)


def print_version():
    """打印版本信息"""
    console.print(f"[bold cyan]DevKit CLI[/bold cyan] 版本: [green]{__version__}[/green]")


@app.callback()
def main_callback(
    version: bool = typer.Option(
        False,
        "--version",
        "-v",
        help="显示版本信息",
        is_eager=True,
    ),
    verbose: bool = typer.Option(
        False,
        "--verbose",
        help="启用详细日志输出",
    ),
):
    """
    DevKit CLI - 开发者工具箱

    提供以下功能模块：
    - [cyan]info[/cyan]: 查看系统信息（CPU、内存、磁盘等）
    - [cyan]file[/cyan]: 文件批量操作（重命名等）
    - [cyan]todo[/cyan]: 本地任务管理

    使用 [bold]devkit <命令> --help[/bold] 查看各命令的详细帮助。
    """
    # 设置日志
    setup_logging(verbose)

    if version:
        print_version()
        raise typer.Exit()


@app.command(name="welcome")
def welcome():
    """
    显示欢迎信息和功能介绍
    """
    print_banner()

    welcome_text = """
[bold green]欢迎使用 DevKit CLI！[/bold green]

这是一个为开发者设计的命令行工具箱，提供以下功能：

[bold cyan]1. 系统信息 (info)[/bold cyan]
   • 查看 CPU 信息（核心数、频率、使用率）
   • 查看内存信息（总容量、使用率）
   • 查看磁盘信息（各分区容量、使用率）
   • 查看系统版本信息

[bold cyan]2. 文件操作 (file)[/bold cyan]
   • 批量重命名文件（支持自定义前缀、自动编号）
   • 文件列表查看
   • 支持 glob 模式匹配和递归处理

[bold cyan]3. 任务管理 (todo)[/bold cyan]
   • 添加、查看、完成任务
   • 任务搜索和筛选
   • 任务统计
   • 数据本地持久化存储

[bold yellow]快速开始：[/bold yellow]
   devkit info              # 查看系统信息
   devkit file rename -h    # 查看文件重命名帮助
   devkit todo add "任务"   # 添加新任务

[dim]提示：使用 --help 查看各命令的详细用法[/dim]
    """.strip()

    panel = Panel(
        welcome_text,
        title="🚀  快速入门",
        border_style="green",
        box=box.ROUNDED,
    )
    console.print(panel)


# 处理直接运行的情况
if __name__ == "__main__":
    app()
