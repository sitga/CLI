"""
文件操作子命令
批量文件重命名，支持自定义前缀、自动编号
"""

import os
import re
from pathlib import Path
from typing import List, Optional
import typer
from rich.console import Console
from rich.table import Table
from rich.prompt import Prompt, Confirm

from ..utils.logger import get_logger, console_print_success, console_print_error, console_print_warning

app = typer.Typer(
    name="file",
    help="批量文件重命名，支持自定义前缀、自动编号"
)
console = Console()


def validate_directory(directory: Path) -> bool:
    """
    验证目录是否存在且可访问
    
    Args:
        directory: 目录路径
    
    Returns:
        目录是否有效
    """
    return directory.exists() and directory.is_dir()


def get_files(directory: Path, pattern: str = "*") -> List[Path]:
    """
    获取目录中的文件列表
    
    Args:
        directory: 目录路径
        pattern: 文件匹配模式
    
    Returns:
        文件路径列表
    """
    files = []
    for item in directory.glob(pattern):
        if item.is_file():
            files.append(item)
    return sorted(files)


def generate_new_name(
    original_name: str,
    prefix: Optional[str] = None,
    suffix: Optional[str] = None,
    number: Optional[int] = None,
    number_width: int = 3,
    keep_extension: bool = True
) -> str:
    """
    生成新文件名
    
    Args:
        original_name: 原始文件名
        prefix: 文件名前缀
        suffix: 文件名后缀
        number: 编号
        number_width: 编号位数
        keep_extension: 是否保留扩展名
    
    Returns:
        新文件名
    """
    path = Path(original_name)
    stem = path.stem
    ext = path.suffix if keep_extension else ""
    
    new_stem = ""
    
    if prefix:
        new_stem += prefix
    
    if number is not None:
        new_stem += str(number).zfill(number_width)
    else:
        new_stem += stem
    
    if suffix:
        new_stem += suffix
    
    return new_stem + ext


def preview_rename(
    files: List[Path],
    prefix: Optional[str] = None,
    suffix: Optional[str] = None,
    start_number: int = 1,
    number_width: int = 3
) -> List[tuple]:
    """
    预览重命名结果
    
    Args:
        files: 文件列表
        prefix: 前缀
        suffix: 后缀
        start_number: 起始编号
        number_width: 编号位数
    
    Returns:
        包含 (原文件名, 新文件名) 的元组列表
    """
    results = []
    for i, file in enumerate(files):
        number = start_number + i if start_number > 0 else None
        new_name = generate_new_name(
            file.name,
            prefix=prefix,
            suffix=suffix,
            number=number,
            number_width=number_width
        )
        results.append((file.name, new_name))
    return results


@app.command("rename")
def rename_files(
    directory: Path = typer.Argument(
        ".",
        exists=True,
        help="要处理的目录路径"
    ),
    prefix: Optional[str] = typer.Option(
        None,
        "--prefix", "-p",
        help="文件名前缀"
    ),
    suffix: Optional[str] = typer.Option(
        None,
        "--suffix", "-s",
        help="文件名后缀"
    ),
    start: int = typer.Option(
        1,
        "--start", "-n",
        min=0,
        help="起始编号（设为 0 则不添加编号）"
    ),
    width: int = typer.Option(
        3,
        "--width", "-w",
        min=1,
        max=10,
        help="编号位数"
    ),
    pattern: str = typer.Option(
        "*",
        "--pattern", "-f",
        help="文件匹配模式（如 *.txt）"
    ),
    dry_run: bool = typer.Option(
        False,
        "--dry-run", "-d",
        help="仅预览，不实际执行"
    ),
    yes: bool = typer.Option(
        False,
        "--yes", "-y",
        help="跳过确认直接执行"
    )
):
    """
    批量重命名文件
    
    支持自定义前缀、后缀和自动编号。
    
    示例:
        devkit file rename . -p "photo_" -n 1
        devkit file rename ./images -p "img_" -s "_backup" -n 1
        devkit file rename . -f "*.txt" -p "doc_" --dry-run
    """
    logger = get_logger()
    logger.info(f"正在扫描目录: {directory}")
    
    if not validate_directory(directory):
        console_print_error(f"目录不存在或无法访问: {directory}")
        raise typer.Exit(1)
    
    files = get_files(directory, pattern)
    
    if not files:
        console_print_warning(f"未找到匹配 '{pattern}' 的文件")
        raise typer.Exit(0)
    
    logger.info(f"找到 {len(files)} 个文件")
    
    results = preview_rename(
        files,
        prefix=prefix,
        suffix=suffix,
        start_number=start,
        number_width=width
    )
    
    _display_preview(results)
    
    if dry_run:
        console_print_info("预览模式，未执行重命名操作")
        return
    
    if not yes:
        if not Confirm.ask("\n是否执行重命名操作？"):
            console_print_warning("操作已取消")
            raise typer.Exit(0)
    
    _execute_rename(directory, results, logger)


def _display_preview(results: List[tuple]) -> None:
    """显示重命名预览表格"""
    table = Table(
        title="[bold cyan]重命名预览[/bold cyan]",
        show_header=True,
        header_style="bold magenta"
    )
    table.add_column("序号", style="dim", width=6)
    table.add_column("原文件名", style="yellow", width=30)
    table.add_column("新文件名", style="green", width=30)
    
    for i, (old_name, new_name) in enumerate(results, 1):
        table.add_row(str(i), old_name, new_name)
    
    console.print()
    console.print(table)


def _execute_rename(
    directory: Path,
    results: List[tuple],
    logger
) -> None:
    """
    执行重命名操作
    
    Args:
        directory: 目录路径
        results: 重命名结果列表
        logger: 日志记录器
    """
    success_count = 0
    error_count = 0
    
    with console.status("[bold green]正在重命名文件...[/bold green]"):
        for old_name, new_name in results:
            old_path = directory / old_name
            new_path = directory / new_name
            
            try:
                if new_path.exists():
                    console_print_warning(f"文件已存在，跳过: {new_name}")
                    error_count += 1
                    continue
                
                old_path.rename(new_path)
                logger.debug(f"重命名: {old_name} -> {new_name}")
                success_count += 1
            except Exception as e:
                console_print_error(f"重命名失败: {old_name} - {e}")
                error_count += 1
    
    console.print()
    console_print_success(f"成功重命名 {success_count} 个文件")
    if error_count > 0:
        console_print_warning(f"失败 {error_count} 个文件")


@app.command("list")
def list_files(
    directory: Path = typer.Argument(
        ".",
        exists=True,
        help="要列出的目录路径"
    ),
    pattern: str = typer.Option(
        "*",
        "--pattern", "-f",
        help="文件匹配模式"
    ),
    show_size: bool = typer.Option(
        False,
        "--size", "-s",
        help="显示文件大小"
    )
):
    """
    列出目录中的文件
    
    示例:
        devkit file list .
        devkit file list ./docs -f "*.md"
        devkit file list . --size
    """
    logger = get_logger()
    logger.info(f"正在列出目录: {directory}")
    
    if not validate_directory(directory):
        console_print_error(f"目录不存在或无法访问: {directory}")
        raise typer.Exit(1)
    
    files = get_files(directory, pattern)
    
    if not files:
        console_print_warning(f"未找到匹配 '{pattern}' 的文件")
        raise typer.Exit(0)
    
    _display_file_list(files, show_size)
    console_print_success(f"共 {len(files)} 个文件")


def _display_file_list(files: List[Path], show_size: bool) -> None:
    """显示文件列表表格"""
    table = Table(
        title="[bold cyan]文件列表[/bold cyan]",
        show_header=True,
        header_style="bold magenta"
    )
    table.add_column("序号", style="dim", width=6)
    table.add_column("文件名", style="cyan", width=40)
    if show_size:
        table.add_column("大小", style="green", width=12)
    
    for i, file in enumerate(files, 1):
        if show_size:
            size = _format_size(file.stat().st_size)
            table.add_row(str(i), file.name, size)
        else:
            table.add_row(str(i), file.name)
    
    console.print()
    console.print(table)


def _format_size(size: int) -> str:
    """
    格式化文件大小
    
    Args:
        size: 文件大小（字节）
    
    Returns:
        格式化后的大小字符串
    """
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size < 1024:
            return f"{size:.2f} {unit}"
        size /= 1024
    return f"{size:.2f} PB"


def console_print_info(message: str) -> None:
    """打印信息消息"""
    console.print(f"[blue]ℹ[/blue] {message}", style="blue")
