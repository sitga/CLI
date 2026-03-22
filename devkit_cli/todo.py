#!/usr/bin/env python3
"""
todo 子命令 - 本地任务管理

功能：
- 添加任务
- 查看任务列表
- 标记任务完成
- 删除任务
- 数据持久化（JSON文件存储）

子命令：
- add: 添加新任务
- list: 查看任务列表
- done: 标记任务完成
- delete: 删除任务
"""

import json
import typer
from pathlib import Path
from typing import Optional
from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Confirm

# 初始化控制台
console = Console()

# 数据存储路径
TODO_FILE = Path.home() / ".devkit_todo.json"

# 创建子命令应用
todo_app = typer.Typer(
    name="todo",
    help="本地任务管理，支持添加、查看、标记完成、删除",
    add_completion=False
)

def register(app: typer.Typer):
    """注册子命令到主应用"""
    app.add_typer(todo_app, name="todo", rich_help_panel="任务管理")

# 数据操作函数
def load_tasks() -> list:
    """从JSON文件加载任务"""
    if not TODO_FILE.exists():
        return []
    
    try:
        with open(TODO_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except json.JSONDecodeError:
        console.print("[warning]任务文件损坏，将创建新文件[/warning]")
        return []
    except Exception as e:
        console.print(f"[error]加载任务失败: {str(e)}[/error]")
        return []

def save_tasks(tasks: list) -> bool:
    """保存任务到JSON文件"""
    try:
        with open(TODO_FILE, 'w', encoding='utf-8') as f:
            json.dump(tasks, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        console.print(f"[error]保存任务失败: {str(e)}[/error]")
        return False

def get_next_id(tasks: list) -> int:
    """获取下一个任务ID"""
    if not tasks:
        return 1
    return max(task['id'] for task in tasks) + 1

# 子命令实现
@todo_app.command("add")
def add_task(
    content: str = typer.Argument(..., help="任务内容", show_default=False),
    priority: int = typer.Option(
        2,
        "--priority", "-p",
        help="优先级 (1=高, 2=中, 3=低)",
        min=1,
        max=3
    )
):
    """
    添加新任务

    示例：
    devkit-cli todo add "完成项目文档"
    devkit-cli todo add "代码审查" --priority 1
    """
    tasks = load_tasks()
    new_task = {
        "id": get_next_id(tasks),
        "content": content,
        "priority": priority,
        "status": "pending",  # pending / done
        "created_at": datetime.now().isoformat(),
        "completed_at": None
    }
    tasks.append(new_task)
    
    if save_tasks(tasks):
        priority_text = ["高", "中", "低"][priority - 1]
        priority_color = ["red", "yellow", "cyan"][priority - 1]
        
        console.print(Panel.fit(
            f"[green]✓ 任务添加成功[/green]\n"
            f"ID: {new_task['id']}\n"
            f"内容: {content}\n"
            f"优先级: [{priority_color}]{priority_text}[/{priority_color}]",
            title="新任务",
            border_style="green"
        ))

@todo_app.command("list")
def list_tasks(
    all: bool = typer.Option(
        False,
        "--all", "-a",
        help="显示所有任务（包括已完成）"
    ),
    priority: Optional[int] = typer.Option(
        None,
        "--priority", "-p",
        help="按优先级筛选 (1=高, 2=中, 3=低)",
        min=1,
        max=3
    )
):
    """
    查看任务列表

    示例：
    devkit-cli todo list
    devkit-cli todo list --all
    devkit-cli todo list --priority 1
    """
    tasks = load_tasks()
    
    # 筛选任务
    if not all:
        tasks = [t for t in tasks if t['status'] == 'pending']
    
    if priority:
        tasks = [t for t in tasks if t['priority'] == priority]
    
    if not tasks:
        console.print("[info]没有找到符合条件的任务[/info]")
        return

    # 创建表格
    table = Table(
        title=f"📋 任务列表 ({len(tasks)})",
        title_style="bold blue",
        show_header=True,
        header_style="bold magenta"
    )
    
    table.add_column("ID", style="cyan", width=6, justify="right")
    table.add_column("状态", style="white", width=8, justify="center")
    table.add_column("优先级", style="white", width=8, justify="center")
    table.add_column("内容", style="green")
    table.add_column("创建时间", style="yellow", width=20)

    # 优先级映射
    priority_map = {1: ("高", "red"), 2: ("中", "yellow"), 3: ("低", "cyan")}

    for task in tasks:
        # 状态图标
        if task['status'] == 'done':
            status = "[green]✓ 完成[/green]"
            content_style = "dim"
        else:
            status = "[yellow]○ 待办[/yellow]"
            content_style = "green"

        # 优先级
        prio_text, prio_color = priority_map[task['priority']]

        # 解析时间
        created_at = datetime.fromisoformat(task['created_at']).strftime("%Y-%m-%d %H:%M")

        table.add_row(
            str(task['id']),
            status,
            f"[{prio_color}]{prio_text}[/{prio_color}]",
            f"[{content_style}]{task['content']}[/{content_style}]",
            created_at
        )

    console.print(table)

    # 统计信息
    all_tasks = load_tasks()
    pending = sum(1 for t in all_tasks if t['status'] == 'pending')
    done = sum(1 for t in all_tasks if t['status'] == 'done')
    console.print(f"[info]统计: 待办 {pending} | 已完成 {done} | 总计 {len(all_tasks)}[/info]")

@todo_app.command("done")
def mark_done(
    task_id: int = typer.Argument(..., help="任务ID", show_default=False)
):
    """
    标记任务完成

    示例：
    devkit-cli todo done 1
    """
    tasks = load_tasks()
    
    for task in tasks:
        if task['id'] == task_id:
            if task['status'] == 'done':
                console.print(f"[warning]任务 {task_id} 已经是完成状态[/warning]")
                return
            
            task['status'] = 'done'
            task['completed_at'] = datetime.now().isoformat()
            
            if save_tasks(tasks):
                console.print(Panel.fit(
                    f"[green]✓ 任务已标记为完成[/green]\n"
                    f"ID: {task_id}\n"
                    f"内容: {task['content']}",
                    title="完成任务",
                    border_style="green"
                ))
            return
    
    console.print(f"[error]未找到 ID 为 {task_id} 的任务[/error]")

@todo_app.command("delete")
def delete_task(
    task_id: int = typer.Argument(..., help="任务ID", show_default=False),
    force: bool = typer.Option(
        False,
        "--force", "-f",
        help="强制删除，不确认"
    )
):
    """
    删除任务

    示例：
    devkit-cli todo delete 1
    devkit-cli todo delete 1 --force
    """
    tasks = load_tasks()
    
    for task in tasks:
        if task['id'] == task_id:
            # 确认删除
            if not force:
                console.print(f"[warning]即将删除任务:[/warning]")
                console.print(f"  ID: {task_id}")
                console.print(f"  内容: {task['content']}")
                console.print(f"  状态: {'已完成' if task['status'] == 'done' else '待办'}")
                
                if not Confirm.ask("\n[red]确认删除？[/red]", default=False):
                    console.print("[info]操作已取消[/info]")
                    return
            
            # 执行删除
            tasks.remove(task)
            if save_tasks(tasks):
                console.print(f"[success]✓ 任务 {task_id} 已删除[/success]")
            return
    
    console.print(f"[error]未找到 ID 为 {task_id} 的任务[/error]")

@todo_app.command("clear")
def clear_tasks(
    completed: bool = typer.Option(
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
    清除所有任务

    示例：
    devkit-cli todo clear --completed
    devkit-cli todo clear --force
    """
    tasks = load_tasks()
    
    if not tasks:
        console.print("[info]没有任务需要清除[/info]")
        return

    if completed:
        to_remove = [t for t in tasks if t['status'] == 'done']
        if not to_remove:
            console.print("[info]没有已完成的任务需要清除[/info]")
            return
        
        count = len(to_remove)
        
        if not force:
            if not Confirm.ask(f"[red]确认清除 {count} 个已完成的任务？[/red]", default=False):
                console.print("[info]操作已取消[/info]")
                return
        
        # 保留未完成的任务
        tasks = [t for t in tasks if t['status'] == 'pending']
        
    else:
        count = len(tasks)
        
        if not force:
            if not Confirm.ask(f"[red]确认清除所有 {count} 个任务？[/red]", default=False):
                console.print("[info]操作已取消[/info]")
                return
        
        tasks = []

    if save_tasks(tasks):
        console.print(f"[success]✓ 已清除 {count} 个任务[/success]")
