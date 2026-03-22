# -*- coding: utf-8 -*-
"""
文件操作命令模块

提供批量文件重命名功能，支持自定义前缀和自动编号。
"""

import re
from pathlib import Path
from typing import List, Optional

import typer
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

from devkit_cli.utils import console, print_error, print_success, print_warning, validate_path

# 创建命令应用
app = typer.Typer(help="文件批量操作", name="file")


def get_files(
    directory: Path,
    pattern: Optional[str] = None,
    recursive: bool = False,
) -> List[Path]:
    """
    获取目录中的文件列表

    Args:
        directory: 目标目录
        pattern: 文件名匹配模式（glob 语法）
        recursive: 是否递归搜索子目录

    Returns:
        文件路径列表
    """
    files = []

    if pattern:
        # 使用 glob 模式匹配
        if recursive:
            matched = directory.rglob(pattern)
        else:
            matched = directory.glob(pattern)
        files = [f for f in matched if f.is_file()]
    else:
        # 获取所有文件
        if recursive:
            files = [f for f in directory.rglob("*") if f.is_file()]
        else:
            files = [f for f in directory.iterdir() if f.is_file()]

    # 按文件名排序
    files.sort(key=lambda x: x.name)
    return files


def generate_new_name(
    original_name: str,
    prefix: str,
    index: int,
    start_number: int = 1,
    digits: int = 3,
    keep_extension: bool = True,
) -> str:
    """
    生成新文件名

    Args:
        original_name: 原始文件名
        prefix: 文件名前缀
        index: 文件序号（从0开始）
        start_number: 起始编号
        digits: 编号位数
        keep_extension: 是否保留原扩展名

    Returns:
        新文件名
    """
    # 计算实际编号
    number = start_number + index
    number_str = str(number).zfill(digits)

    if keep_extension:
        # 保留原扩展名
        original_path = Path(original_name)
        extension = original_path.suffix
        new_name = f"{prefix}{number_str}{extension}"
    else:
        new_name = f"{prefix}{number_str}"

    return new_name


def preview_rename(
    files: List[Path],
    prefix: str,
    start_number: int = 1,
    digits: int = 3,
    keep_extension: bool = True,
) -> Table:
    """
    预览重命名结果

    Args:
        files: 文件列表
        prefix: 文件名前缀
        start_number: 起始编号
        digits: 编号位数
        keep_extension: 是否保留原扩展名

    Returns:
        预览表格
    """
    table = Table(title="📋  重命名预览", show_header=True, header_style="bold cyan")
    table.add_column("序号", style="cyan", justify="right")
    table.add_column("原文件名", style="yellow")
    table.add_column("→", style="white", justify="center")
    table.add_column("新文件名", style="green")

    for idx, file in enumerate(files):
        new_name = generate_new_name(
            file.name,
            prefix,
            idx,
            start_number,
            digits,
            keep_extension,
        )
        table.add_row(
            str(idx + 1),
            file.name,
            "→",
            new_name,
        )

    return table


@app.command(name="rename")
def rename_files(
    directory: str = typer.Argument(
        ".",
        help="目标目录路径",
        metavar="DIRECTORY",
    ),
    prefix: str = typer.Option(
        "file_",
        "--prefix",
        "-p",
        help="文件名前缀",
    ),
    pattern: Optional[str] = typer.Option(
        None,
        "--pattern",
        "-P",
        help="文件匹配模式（如: *.jpg, *.txt）",
    ),
    start_number: int = typer.Option(
        1,
        "--start",
        "-s",
        help="起始编号",
        min=0,
        max=999999,
    ),
    digits: int = typer.Option(
        3,
        "--digits",
        "-d",
        help="编号位数",
        min=1,
        max=10,
    ),
    recursive: bool = typer.Option(
        False,
        "--recursive",
        "-r",
        help="递归处理子目录",
    ),
    keep_extension: bool = typer.Option(
        True,
        "--keep-ext/--no-keep-ext",
        "-k/-K",
        help="是否保留原文件扩展名",
    ),
    dry_run: bool = typer.Option(
        False,
        "--dry-run",
        "-n",
        help="仅预览，不实际执行重命名",
    ),
    force: bool = typer.Option(
        False,
        "--force",
        "-f",
        help="跳过确认直接执行",
    ),
):
    """
    批量重命名文件

    示例:
        devkit file rename ./photos -p "img_" -P "*.jpg" -s 1 -d 3
        devkit file rename ./docs -p "doc_" --dry-run
    """
    try:
        # 验证目录
        target_dir = validate_path(directory, must_exist=True)

        if not target_dir.is_dir():
            print_error(f"指定路径不是目录: {directory}")
            raise typer.Exit(1)

        # 获取文件列表
        files = get_files(target_dir, pattern, recursive)

        if not files:
            print_warning("未找到匹配的文件")
            raise typer.Exit(0)

        # 显示预览
        preview_table = preview_rename(
            files,
            prefix,
            start_number,
            digits,
            keep_extension,
        )
        console.print(preview_table)
        console.print()

        # 如果是预览模式，直接退出
        if dry_run:
            print_info("这是预览模式，未实际执行重命名操作")
            raise typer.Exit(0)

        # 确认执行
        if not force:
            confirm = typer.confirm(f"确认重命名以上 {len(files)} 个文件？")
            if not confirm:
                print_info("操作已取消")
                raise typer.Exit(0)

        # 执行重命名
        success_count = 0
        error_count = 0
        skipped_count = 0

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task("正在重命名...", total=len(files))

            for idx, file in enumerate(files):
                new_name = generate_new_name(
                    file.name,
                    prefix,
                    idx,
                    start_number,
                    digits,
                    keep_extension,
                )
                new_path = file.parent / new_name

                progress.update(task, description=f"处理: {file.name} → {new_name}")

                # 检查目标文件是否已存在
                if new_path.exists() and new_path != file:
                    print_warning(f"跳过: 目标文件已存在 {new_name}")
                    skipped_count += 1
                    progress.advance(task)
                    continue

                try:
                    file.rename(new_path)
                    success_count += 1
                except Exception as e:
                    print_error(f"重命名失败 {file.name}: {e}")
                    error_count += 1

                progress.advance(task)

        # 显示结果
        console.print()
        if error_count == 0 and skipped_count == 0:
            print_success(f"成功重命名 {success_count} 个文件")
        else:
            summary = f"成功: {success_count}, 失败: {error_count}, 跳过: {skipped_count}"
            if error_count > 0:
                print_error(summary, title="重命名完成（有错误）")
            else:
                print_warning(summary, title="重命名完成")

    except Exception as e:
        print_error(f"操作失败: {e}")
        raise typer.Exit(1)


@app.command(name="list")
def list_files(
    directory: str = typer.Argument(
        ".",
        help="目标目录路径",
        metavar="DIRECTORY",
    ),
    pattern: Optional[str] = typer.Option(
        None,
        "--pattern",
        "-p",
        help="文件匹配模式",
    ),
    recursive: bool = typer.Option(
        False,
        "--recursive",
        "-r",
        help="递归列出子目录",
    ),
):
    """
    列出目录中的文件

    示例:
        devkit file list ./photos -p "*.jpg"
        devkit file list ./docs -r
    """
    try:
        target_dir = validate_path(directory, must_exist=True)

        if not target_dir.is_dir():
            print_error(f"指定路径不是目录: {directory}")
            raise typer.Exit(1)

        files = get_files(target_dir, pattern, recursive)

        if not files:
            print_warning("目录为空或未找到匹配的文件")
            raise typer.Exit(0)

        table = Table(title=f"📁  文件列表: {target_dir}", show_header=True, header_style="bold cyan")
        table.add_column("序号", style="cyan", justify="right")
        table.add_column("文件名", style="green")
        table.add_column("大小", style="yellow", justify="right")
        table.add_column("修改时间", style="blue")

        for idx, file in enumerate(files, 1):
            stat = file.stat()
            from devkit_cli.utils import format_bytes, format_timestamp
            size = format_bytes(stat.st_size)
            mtime = format_timestamp(stat.st_mtime)

            # 递归模式下显示相对路径
            name = str(file.relative_to(target_dir)) if recursive else file.name

            table.add_row(str(idx), name, size, mtime)

        console.print(table)
        console.print(f"\n总计: {len(files)} 个文件")

    except Exception as e:
        print_error(f"操作失败: {e}")
        raise typer.Exit(1)
