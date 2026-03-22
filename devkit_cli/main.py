#!/usr/bin/env python3
"""
devkit-cli - 开发者工具集命令行工具

一个基于 Python + Typer + Rich 构建的现代化 CLI 工具
提供系统信息查看、文件批量重命名、任务管理等功能
"""

import typer
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

from .commands import info_app, file_app, todo_app
from .utils.logger import setup_logger, console_print_success
from . import __version__

app = typer.Typer(
    name="devkit",
    help="开发者工具集 CLI - 系统信息、文件操作、任务管理",
    add_completion=False
)

console = Console()

app.add_typer(info_app, name="info")
app.add_typer(file_app, name="file")
app.add_typer(todo_app, name="todo")


@app.callback(invoke_without_command=True)
def main(
    version: bool = typer.Option(
        False,
        "--version", "-v",
        help="显示版本信息"
    )
):
    """
    devkit-cli - 开发者工具集命令行工具
    
    提供以下功能:
    - info: 查看本机系统信息
    - file: 批量文件重命名
    - todo: 本地任务管理
    
    使用 devkit <command> --help 查看子命令帮助
    """
    setup_logger()
    
    if version:
        _show_version()
        raise typer.Exit()


def _show_version() -> None:
    """显示版本信息"""
    version_text = Text()
    version_text.append("devkit-cli ", style="bold cyan")
    version_text.append(f"v{__version__}", style="bold green")
    
    console.print()
    console.print(Panel(
        version_text,
        title="[bold]版本信息[/bold]",
        border_style="cyan",
        padding=(1, 2)
    ))
    console.print()


@app.command("version")
def show_version():
    """
    显示版本信息
    
    示例:
        devkit version
    """
    _show_version()
    console_print_success("devkit-cli 已就绪")


def cli():
    """CLI 入口点"""
    app()


if __name__ == "__main__":
    cli()
