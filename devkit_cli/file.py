#!/usr/bin/env python3
"""
file 子命令 - 批量文件重命名

功能：
- 批量重命名指定目录下的文件
- 支持自定义前缀
- 支持自动编号
- 支持指定文件扩展名过滤

参数：
- directory: 目标目录（默认为当前目录）
- prefix: 文件名前缀
- start: 起始编号（默认为1）
- extension: 指定文件扩展名（如 .txt, .jpg）
- dry-run: 预览模式，不实际执行重命名
"""

import os
import typer
from pathlib import Path
from typing import Optional
from rich.console import Console
from rich.table import Table
from rich.prompt import Confirm

# 初始化控制台
console = Console()

def register(app: typer.Typer):
    """注册子命令到主应用"""
    @app.command(
        name="file",
        help="批量文件重命名，支持自定义前缀、自动编号",
        rich_help_panel="文件工具"
    )
    def file_command(
        directory: str = typer.Argument(
            ".",
            help="目标目录（默认为当前目录）",
            show_default=True
        ),
        prefix: str = typer.Option(
            ...,
            "--prefix", "-p",
            help="文件名前缀（必填）",
            prompt="请输入文件名前缀",
            show_default=False
        ),
        start: int = typer.Option(
            1,
            "--start", "-s",
            help="起始编号",
            min=1,
            show_default=True
        ),
        extension: Optional[str] = typer.Option(
            None,
            "--ext", "-e",
            help="指定文件扩展名过滤（如 .txt, .jpg）",
            show_default=False
        ),
        dry_run: bool = typer.Option(
            False,
            "--dry-run", "-d",
            help="预览模式，不实际执行重命名"
        )
    ):
        """
        批量重命名文件，支持自定义前缀和自动编号。

        示例：
        devkit-cli file --prefix "photo" --start 100 --ext ".jpg"
        devkit-cli file ./docs --prefix "doc" --dry-run
        """
        # 参数校验
        if extension and not extension.startswith('.'):
            extension = f".{extension}"

        # 转换为Path对象
        dir_path = Path(directory).resolve()

        # 检查目录是否存在
        if not dir_path.is_dir():
            console.print(f"[error]错误：目录不存在[/error]")
            console.print(f"[info]路径: {dir_path}[/info]")
            raise typer.Exit(code=1)

        # 获取文件列表
        files = get_files(dir_path, extension)

        if not files:
            console.print(f"[warning]警告：未找到符合条件的文件[/warning]")
            console.print(f"[info]目录: {dir_path}[/info]")
            if extension:
                console.print(f"[info]扩展名: {extension}[/info]")
            raise typer.Exit(code=0)

        # 生成重命名计划
        rename_plan = generate_rename_plan(files, prefix, start)

        # 显示预览
        show_preview(rename_plan, dry_run)

        # 执行重命名（非预览模式）
        if not dry_run:
            if Confirm.ask("\n[yellow]是否确认执行重命名？[/yellow]", default=False):
                execute_rename(rename_plan)
            else:
                console.print("[info]操作已取消[/info]")

def get_files(dir_path: Path, extension: Optional[str] = None) -> list[Path]:
    """获取目录下的文件列表（排除目录和隐藏文件）"""
    files = []
    for item in dir_path.iterdir():
        # 跳过目录、隐藏文件和当前脚本
        if item.is_file() and not item.name.startswith('.'):
            if extension:
                if item.suffix.lower() == extension.lower():
                    files.append(item)
            else:
                files.append(item)
    return sorted(files)

def generate_rename_plan(files: list[Path], prefix: str, start: int) -> list[tuple[Path, str]]:
    """生成重命名计划"""
    plan = []
    for index, file_path in enumerate(files, start=start):
        # 获取文件扩展名
        ext = file_path.suffix
        # 生成新文件名
        new_name = f"{prefix}{index:03d}{ext}"
        plan.append((file_path, new_name))
    return plan

def show_preview(rename_plan: list[tuple[Path, str]], dry_run: bool) -> None:
    """显示重命名预览"""
    # 标题
    if dry_run:
        title = "📋 重命名预览（预览模式，不实际执行）"
    else:
        title = "📋 重命名预览"

    # 创建表格
    table = Table(
        title=title,
        title_style="bold blue",
        show_header=True,
        header_style="bold magenta"
    )
    table.add_column("#", style="cyan", width=4, justify="right")
    table.add_column("原文件名", style="yellow")
    table.add_column("→", style="white", width=2, justify="center")
    table.add_column("新文件名", style="green")

    for idx, (old_path, new_name) in enumerate(rename_plan, 1):
        table.add_row(
            str(idx),
            old_path.name,
            "→",
            new_name
        )

    console.print(table)
    console.print(f"[info]总计: {len(rename_plan)} 个文件[/info]")

def execute_rename(rename_plan: list[tuple[Path, str]]) -> None:
    """执行重命名操作"""
    success_count = 0
    error_count = 0

    console.print("\n[info]正在执行重命名...[/info]")

    for old_path, new_name in rename_plan:
        try:
            new_path = old_path.parent / new_name
            
            # 检查新文件名是否已存在
            if new_path.exists():
                console.print(f"[warning]跳过: {new_name} 已存在[/warning]")
                continue

            # 执行重命名
            old_path.rename(new_path)
            console.print(f"[success]✓ {old_path.name} → {new_name}[/success]")
            success_count += 1

        except Exception as e:
            console.print(f"[error]✗ {old_path.name} 失败: {str(e)}[/error]")
            error_count += 1

    # 显示结果摘要
    console.print("\n[title]重命名完成[/title]")
    console.print(f"[success]成功: {success_count} 个[/success]")
    if error_count > 0:
        console.print(f"[error]失败: {error_count} 个[/error]")
