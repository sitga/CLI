#!/usr/bin/env python3
"""
devkit-cli - 开发者工具包命令行工具

功能：
1. info - 查看本机系统信息
2. file - 批量文件重命名
3. todo - 本地任务管理

技术栈：Python + Typer + Rich
"""

import typer
from rich.console import Console
from rich.theme import Theme
from pathlib import Path

# 自定义主题
custom_theme = Theme({
    "info": "cyan",
    "success": "green",
    "warning": "yellow",
    "error": "red bold",
    "title": "blue bold",
    "highlight": "magenta"
})

# 初始化控制台
console = Console(theme=custom_theme)
app = typer.Typer(
    name="devkit-cli",
    help="开发者工具包命令行工具",
    add_completion=False,
    rich_markup_mode="rich"
)

# 导入子命令模块和工具函数
from devkit_cli import info, file, todo
from devkit_cli.utils import setup_logging

# 全局选项
@app.callback(invoke_without_command=True)
def main(
    ctx: typer.Context,
    log_level: str = typer.Option(
        "INFO",
        "--log-level",
        help="日志级别: DEBUG, INFO, WARNING, ERROR, CRITICAL",
        case_sensitive=False
    ),
    log_file: bool = typer.Option(
        False,
        "--log-file",
        help="是否写入日志文件（存储在用户目录 .devkit_logs）"
    )
):
    """
    devkit-cli - 开发者工具包命令行工具

    提供系统信息查看、文件批量重命名、任务管理等功能。
    """
    # 设置日志
    log_path = None
    if log_file:
        log_dir = Path.home() / ".devkit_logs"
        log_dir.mkdir(exist_ok=True)
        log_path = log_dir / "devkit-cli.log"
    
    setup_logging(log_level, log_path)

    if ctx.invoked_subcommand is None:
        console.print("[title]devkit-cli - 开发者工具包[/title]")
        console.print("[info]使用 --help 查看帮助文档[/info]")
        console.print("[info]支持的子命令: info, file, todo[/info]")

# 添加子命令
info.register(app)
file.register(app)
todo.register(app)

if __name__ == "__main__":
    app()
