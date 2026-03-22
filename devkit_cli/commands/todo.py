"""
任务管理子命令
本地任务管理，支持添加、查看、标记完成、删除
"""

import json
from datetime import datetime
from pathlib import Path
from typing import List, Optional
import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from ..utils.logger import get_logger, console_print_success, console_print_error, console_print_warning, console_print_info

app = typer.Typer(
    name="todo",
    help="本地任务管理，支持添加、查看、标记完成、删除"
)
console = Console()

TODO_DIR = Path.home() / ".devkit"
TODO_FILE = TODO_DIR / "todos.json"


def ensure_todo_file() -> None:
    """确保任务文件存在"""
    TODO_DIR.mkdir(parents=True, exist_ok=True)
    if not TODO_FILE.exists():
        save_todos([])


def load_todos() -> List[dict]:
    """
    加载任务列表
    
    Returns:
        任务列表
    """
    ensure_todo_file()
    try:
        with open(TODO_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        return []


def save_todos(todos: List[dict]) -> None:
    """
    保存任务列表
    
    Args:
        todos: 任务列表
    """
    TODO_DIR.mkdir(parents=True, exist_ok=True)
    with open(TODO_FILE, "w", encoding="utf-8") as f:
        json.dump(todos, f, ensure_ascii=False, indent=2)


def get_next_id(todos: List[dict]) -> int:
    """
    获取下一个任务 ID
    
    Args:
        todos: 任务列表
    
    Returns:
        新的任务 ID
    """
    if not todos:
        return 1
    return max(todo["id"] for todo in todos) + 1


def create_todo(
    title: str,
    priority: str = "medium",
    category: Optional[str] = None
) -> dict:
    """
    创建新任务
    
    Args:
        title: 任务标题
        priority: 优先级 (high/medium/low)
        category: 分类
    
    Returns:
        任务字典
    """
    return {
        "id": 0,
        "title": title,
        "priority": priority,
        "category": category,
        "completed": False,
        "created_at": datetime.now().isoformat(),
        "completed_at": None
    }


@app.command("add")
def add_todo(
    title: str = typer.Argument(
        ...,
        help="任务标题"
    ),
    priority: str = typer.Option(
        "medium",
        "--priority", "-p",
        help="优先级: high, medium, low"
    ),
    category: Optional[str] = typer.Option(
        None,
        "--category", "-c",
        help="任务分类"
    )
):
    """
    添加新任务
    
    示例:
        devkit todo add "完成项目报告"
        devkit todo add "修复Bug" -p high -c work
    """
    logger = get_logger()
    
    if priority not in ["high", "medium", "low"]:
        console_print_error("优先级必须是: high, medium, low")
        raise typer.Exit(1)
    
    todos = load_todos()
    new_todo = create_todo(title, priority, category)
    new_todo["id"] = get_next_id(todos)
    todos.append(new_todo)
    save_todos(todos)
    
    logger.info(f"添加任务: {title}")
    console_print_success(f"任务已添加 [#{new_todo['id']}] {title}")


@app.command("list")
def list_todos(
    all: bool = typer.Option(
        False,
        "--all", "-a",
        help="显示所有任务（包括已完成）"
    ),
    priority: Optional[str] = typer.Option(
        None,
        "--priority", "-p",
        help="按优先级筛选: high, medium, low"
    ),
    category: Optional[str] = typer.Option(
        None,
        "--category", "-c",
        help="按分类筛选"
    )
):
    """
    查看任务列表
    
    示例:
        devkit todo list
        devkit todo list --all
        devkit todo list -p high
    """
    logger = get_logger()
    logger.info("查看任务列表")
    
    todos = load_todos()
    
    if not all:
        todos = [t for t in todos if not t["completed"]]
    
    if priority:
        todos = [t for t in todos if t["priority"] == priority]
    
    if category:
        todos = [t for t in todos if t.get("category") == category]
    
    if not todos:
        if all:
            console_print_info("暂无任务")
        else:
            console_print_info("暂无待办任务（使用 --all 查看所有任务）")
        return
    
    _display_todo_list(todos)


@app.command("done")
def complete_todo(
    task_id: int = typer.Argument(
        ...,
        help="任务 ID"
    )
):
    """
    标记任务为完成
    
    示例:
        devkit todo done 1
    """
    logger = get_logger()
    todos = load_todos()
    
    for todo in todos:
        if todo["id"] == task_id:
            if todo["completed"]:
                console_print_warning(f"任务 #{task_id} 已完成")
                raise typer.Exit(0)
            
            todo["completed"] = True
            todo["completed_at"] = datetime.now().isoformat()
            save_todos(todos)
            
            logger.info(f"完成任务: {todo['title']}")
            console_print_success(f"任务已完成 [#{task_id}] {todo['title']}")
            return
    
    console_print_error(f"未找到任务 #{task_id}")
    raise typer.Exit(1)


@app.command("undo")
def undo_complete(
    task_id: int = typer.Argument(
        ...,
        help="任务 ID"
    )
):
    """
    取消任务完成状态
    
    示例:
        devkit todo undo 1
    """
    logger = get_logger()
    todos = load_todos()
    
    for todo in todos:
        if todo["id"] == task_id:
            if not todo["completed"]:
                console_print_warning(f"任务 #{task_id} 未完成")
                raise typer.Exit(0)
            
            todo["completed"] = False
            todo["completed_at"] = None
            save_todos(todos)
            
            logger.info(f"取消完成: {todo['title']}")
            console_print_success(f"已取消完成 [#{task_id}] {todo['title']}")
            return
    
    console_print_error(f"未找到任务 #{task_id}")
    raise typer.Exit(1)


@app.command("remove")
def remove_todo(
    task_id: int = typer.Argument(
        ...,
        help="任务 ID"
    ),
    force: bool = typer.Option(
        False,
        "--force", "-f",
        help="强制删除，不确认"
    )
):
    """
    删除任务
    
    示例:
        devkit todo remove 1
        devkit todo remove 1 --force
    """
    logger = get_logger()
    todos = load_todos()
    
    for i, todo in enumerate(todos):
        if todo["id"] == task_id:
            if not force:
                from rich.prompt import Confirm
                if not Confirm.ask(f"确定删除任务 [#{task_id}] {todo['title']}？"):
                    console_print_warning("操作已取消")
                    raise typer.Exit(0)
            
            todos.pop(i)
            save_todos(todos)
            
            logger.info(f"删除任务: {todo['title']}")
            console_print_success(f"任务已删除 [#{task_id}] {todo['title']}")
            return
    
    console_print_error(f"未找到任务 #{task_id}")
    raise typer.Exit(1)


@app.command("clear")
def clear_todos(
    completed_only: bool = typer.Option(
        False,
        "--completed", "-c",
        help="仅清除已完成的任务"
    ),
    force: bool = typer.Option(
        False,
        "--force", "-f",
        help="强制清除，不确认"
    )
):
    """
    清除任务
    
    示例:
        devkit todo clear
        devkit todo clear --completed
    """
    logger = get_logger()
    todos = load_todos()
    
    if completed_only:
        to_remove = [t for t in todos if t["completed"]]
        if not to_remove:
            console_print_info("没有已完成的任务")
            return
        count = len(to_remove)
        message = f"确定删除 {count} 个已完成的任务？"
    else:
        if not todos:
            console_print_info("暂无任务")
            return
        count = len(todos)
        message = f"确定删除所有 {count} 个任务？"
    
    if not force:
        from rich.prompt import Confirm
        if not Confirm.ask(message):
            console_print_warning("操作已取消")
            raise typer.Exit(0)
    
    if completed_only:
        todos = [t for t in todos if not t["completed"]]
    else:
        todos = []
    
    save_todos(todos)
    logger.info(f"清除 {count} 个任务")
    console_print_success(f"已清除 {count} 个任务")


@app.command("edit")
def edit_todo(
    task_id: int = typer.Argument(
        ...,
        help="任务 ID"
    ),
    title: Optional[str] = typer.Option(
        None,
        "--title", "-t",
        help="新标题"
    ),
    priority: Optional[str] = typer.Option(
        None,
        "--priority", "-p",
        help="新优先级: high, medium, low"
    ),
    category: Optional[str] = typer.Option(
        None,
        "--category", "-c",
        help="新分类"
    )
):
    """
    编辑任务
    
    示例:
        devkit todo edit 1 -t "新标题"
        devkit todo edit 1 -p high -c work
    """
    logger = get_logger()
    todos = load_todos()
    
    for todo in todos:
        if todo["id"] == task_id:
            updated = False
            
            if title:
                todo["title"] = title
                updated = True
            
            if priority:
                if priority not in ["high", "medium", "low"]:
                    console_print_error("优先级必须是: high, medium, low")
                    raise typer.Exit(1)
                todo["priority"] = priority
                updated = True
            
            if category is not None:
                todo["category"] = category
                updated = True
            
            if not updated:
                console_print_warning("未指定要更新的内容")
                raise typer.Exit(0)
            
            save_todos(todos)
            logger.info(f"更新任务: {todo['title']}")
            console_print_success(f"任务已更新 [#{task_id}] {todo['title']}")
            return
    
    console_print_error(f"未找到任务 #{task_id}")
    raise typer.Exit(1)


@app.command("stats")
def show_stats():
    """
    显示任务统计
    
    示例:
        devkit todo stats
    """
    logger = get_logger()
    logger.info("查看任务统计")
    
    todos = load_todos()
    
    if not todos:
        console_print_info("暂无任务")
        return
    
    total = len(todos)
    completed = sum(1 for t in todos if t["completed"])
    pending = total - completed
    
    high_priority = sum(1 for t in todos if t["priority"] == "high" and not t["completed"])
    medium_priority = sum(1 for t in todos if t["priority"] == "medium" and not t["completed"])
    low_priority = sum(1 for t in todos if t["priority"] == "low" and not t["completed"])
    
    categories = {}
    for t in todos:
        cat = t.get("category") or "未分类"
        categories[cat] = categories.get(cat, 0) + 1
    
    stats_text = f"""
[bold cyan]任务统计[/bold cyan]

[bold]总览[/bold]
  总任务数: {total}
  已完成: [green]{completed}[/green]
  待办: [yellow]{pending}[/yellow]
  完成率: [bold]{completed/total*100:.1f}%[/bold]

[bold]待办优先级[/bold]
  高: [red]{high_priority}[/red]
  中: [yellow]{medium_priority}[/yellow]
  低: [green]{low_priority}[/green]

[bold]分类分布[/bold]
"""
    for cat, count in sorted(categories.items()):
        stats_text += f"  {cat}: {count}\n"
    
    console.print(Panel(stats_text, border_style="cyan"))


def _display_todo_list(todos: List[dict]) -> None:
    """显示任务列表表格"""
    table = Table(
        title="[bold cyan]任务列表[/bold cyan]",
        show_header=True,
        header_style="bold magenta"
    )
    table.add_column("ID", style="dim", width=4)
    table.add_column("状态", width=6)
    table.add_column("优先级", width=8)
    table.add_column("标题", width=35)
    table.add_column("分类", width=10)
    table.add_column("创建时间", width=16)
    
    priority_colors = {
        "high": "red",
        "medium": "yellow",
        "low": "green"
    }
    
    for todo in todos:
        status = "[green]✓[/green]" if todo["completed"] else "[ ]"
        priority = todo["priority"]
        priority_str = f"[{priority_colors.get(priority, 'white')}]{priority}[/{priority_colors.get(priority, 'white')}]"
        category = todo.get("category") or "-"
        
        created_at = todo.get("created_at", "")
        if created_at:
            try:
                dt = datetime.fromisoformat(created_at)
                created_str = dt.strftime("%m-%d %H:%M")
            except:
                created_str = "-"
        else:
            created_str = "-"
        
        title = todo["title"]
        if todo["completed"]:
            title = f"[dim]{title}[/dim]"
        
        table.add_row(
            str(todo["id"]),
            status,
            priority_str,
            title,
            category,
            created_str
        )
    
    console.print()
    console.print(table)
