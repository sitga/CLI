# -*- coding: utf-8 -*-
"""
任务管理命令模块

提供本地任务管理功能，支持添加、查看、标记完成和删除任务。
"""

import json
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import List, Optional

import typer
from rich.panel import Panel
from rich.table import Table

from devkit_cli.utils import console, format_timestamp, get_data_dir, print_error, print_info, print_success, print_warning

# 创建命令应用
app = typer.Typer(help="本地任务管理", name="todo")

# 数据文件路径
TODO_FILE = get_data_dir() / "todos.json"


class TaskStatus(str, Enum):
    """任务状态枚举"""
    PENDING = "pending"
    COMPLETED = "completed"


class Task:
    """任务数据类"""

    def __init__(
        self,
        id: int,
        title: str,
        description: str = "",
        status: TaskStatus = TaskStatus.PENDING,
        created_at: Optional[float] = None,
        completed_at: Optional[float] = None,
    ):
        self.id = id
        self.title = title
        self.description = description
        self.status = status
        self.created_at = created_at or datetime.now().timestamp()
        self.completed_at = completed_at

    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "status": self.status.value,
            "created_at": self.created_at,
            "completed_at": self.completed_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        """从字典创建实例"""
        return cls(
            id=data["id"],
            title=data["title"],
            description=data.get("description", ""),
            status=TaskStatus(data.get("status", "pending")),
            created_at=data.get("created_at"),
            completed_at=data.get("completed_at"),
        )

    def mark_completed(self) -> None:
        """标记为已完成"""
        self.status = TaskStatus.COMPLETED
        self.completed_at = datetime.now().timestamp()

    def mark_pending(self) -> None:
        """标记为待办"""
        self.status = TaskStatus.PENDING
        self.completed_at = None

    @property
    def is_completed(self) -> bool:
        """是否已完成"""
        return self.status == TaskStatus.COMPLETED


class TaskManager:
    """任务管理器"""

    def __init__(self, data_file: Path = TODO_FILE):
        self.data_file = data_file
        self.tasks: List[Task] = []
        self._next_id = 1
        self._load()

    def _load(self) -> None:
        """从文件加载任务"""
        if self.data_file.exists():
            try:
                with open(self.data_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.tasks = [Task.from_dict(t) for t in data.get("tasks", [])]
                    self._next_id = data.get("next_id", 1)
            except (json.JSONDecodeError, KeyError) as e:
                print_warning(f"加载任务数据失败，创建新数据文件: {e}")
                self.tasks = []
                self._next_id = 1

    def _save(self) -> None:
        """保存任务到文件"""
        data = {
            "tasks": [t.to_dict() for t in self.tasks],
            "next_id": self._next_id,
        }
        with open(self.data_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def add(self, title: str, description: str = "") -> Task:
        """
        添加新任务

        Args:
            title: 任务标题
            description: 任务描述

        Returns:
            新创建的任务
        """
        task = Task(
            id=self._next_id,
            title=title,
            description=description,
        )
        self.tasks.append(task)
        self._next_id += 1
        self._save()
        return task

    def get(self, task_id: int) -> Optional[Task]:
        """
        获取指定任务

        Args:
            task_id: 任务ID

        Returns:
            任务对象，不存在则返回 None
        """
        for task in self.tasks:
            if task.id == task_id:
                return task
        return None

    def list(
        self,
        status: Optional[TaskStatus] = None,
        search: Optional[str] = None,
    ) -> List[Task]:
        """
        获取任务列表

        Args:
            status: 按状态筛选
            search: 按关键词搜索

        Returns:
            任务列表
        """
        result = self.tasks

        if status:
            result = [t for t in result if t.status == status]

        if search:
            search_lower = search.lower()
            result = [
                t for t in result
                if search_lower in t.title.lower() or search_lower in t.description.lower()
            ]

        # 按创建时间倒序
        result.sort(key=lambda x: x.created_at, reverse=True)
        return result

    def complete(self, task_id: int) -> Optional[Task]:
        """
        标记任务为已完成

        Args:
            task_id: 任务ID

        Returns:
            更新后的任务，不存在则返回 None
        """
        task = self.get(task_id)
        if task:
            task.mark_completed()
            self._save()
        return task

    def uncomplete(self, task_id: int) -> Optional[Task]:
        """
        标记任务为待办

        Args:
            task_id: 任务ID

        Returns:
            更新后的任务，不存在则返回 None
        """
        task = self.get(task_id)
        if task:
            task.mark_pending()
            self._save()
        return task

    def delete(self, task_id: int) -> bool:
        """
        删除任务

        Args:
            task_id: 任务ID

        Returns:
            是否删除成功
        """
        for i, task in enumerate(self.tasks):
            if task.id == task_id:
                self.tasks.pop(i)
                self._save()
                return True
        return False

    def clear_completed(self) -> int:
        """
        清除所有已完成任务

        Returns:
            清除的任务数量
        """
        count = len([t for t in self.tasks if t.is_completed])
        self.tasks = [t for t in self.tasks if not t.is_completed]
        self._save()
        return count

    def get_stats(self) -> dict:
        """
        获取统计信息

        Returns:
            统计字典
        """
        total = len(self.tasks)
        completed = len([t for t in self.tasks if t.is_completed])
        pending = total - completed
        return {
            "total": total,
            "completed": completed,
            "pending": pending,
        }


def create_task_table(tasks: List[Task], title: str = "任务列表") -> Table:
    """
    创建任务表格

    Args:
        tasks: 任务列表
        title: 表格标题

    Returns:
        格式化的 Rich Table
    """
    table = Table(title=f"📋  {title}", show_header=True, header_style="bold cyan")
    table.add_column("ID", style="cyan", justify="right")
    table.add_column("状态", style="green", justify="center")
    table.add_column("标题", style="white")
    table.add_column("描述", style="dim")
    table.add_column("创建时间", style="blue")

    for task in tasks:
        status_icon = "✓" if task.is_completed else "○"
        status_style = "green" if task.is_completed else "yellow"
        title_style = "strike dim" if task.is_completed else ""

        # 截断描述
        desc = task.description[:30] + "..." if len(task.description) > 30 else task.description

        table.add_row(
            str(task.id),
            f"[{status_style}]{status_icon}[/{status_style}]",
            f"[{title_style}]{task.title}[/{title_style}]" if title_style else task.title,
            desc or "-",
            format_timestamp(task.created_at),
        )

    return table


# 全局任务管理器实例
manager = TaskManager()


@app.command(name="add")
def add_task(
    title: str = typer.Argument(..., help="任务标题"),
    description: str = typer.Option("", "--desc", "-d", help="任务描述"),
):
    """
    添加新任务

    示例:
        devkit todo add "完成报告" -d "编写本周工作总结"
    """
    try:
        task = manager.add(title, description)
        print_success(f"任务已添加 (ID: {task.id})", title="添加成功")

        # 显示任务详情
        console.print(f"\n[bold]标题:[/bold] {task.title}")
        if task.description:
            console.print(f"[bold]描述:[/bold] {task.description}")
        console.print(f"[bold]状态:[/bold] 待办")

    except Exception as e:
        print_error(f"添加任务失败: {e}")
        raise typer.Exit(1)


@app.command(name="list")
def list_tasks(
    all: bool = typer.Option(False, "--all", "-a", help="显示所有任务（包括已完成）"),
    completed: bool = typer.Option(False, "--completed", "-c", help="仅显示已完成任务"),
    search: Optional[str] = typer.Option(None, "--search", "-s", help="搜索关键词"),
):
    """
    查看任务列表

    示例:
        devkit todo list
        devkit todo list --all
        devkit todo list --search "报告"
    """
    try:
        # 确定筛选状态
        status = None
        if completed:
            status = TaskStatus.COMPLETED
        elif not all:
            status = TaskStatus.PENDING

        tasks = manager.list(status=status, search=search)

        if not tasks:
            if search:
                print_info(f"未找到包含 '{search}' 的任务")
            elif completed:
                print_info("没有已完成的任务")
            elif not all:
                print_info("没有待办任务")
            else:
                print_info("任务列表为空")
            raise typer.Exit(0)

        # 确定标题
        if search:
            title = f"搜索结果: '{search}'"
        elif completed:
            title = "已完成任务"
        elif not all:
            title = "待办任务"
        else:
            title = "所有任务"

        table = create_task_table(tasks, title)
        console.print(table)

        # 显示统计
        stats = manager.get_stats()
        console.print(f"\n统计: 总计 {stats['total']} | 待办 {stats['pending']} | 已完成 {stats['completed']}")

    except Exception as e:
        print_error(f"获取任务列表失败: {e}")
        raise typer.Exit(1)


@app.command(name="done")
def complete_task(
    task_id: int = typer.Argument(..., help="任务ID"),
):
    """
    标记任务为已完成

    示例:
        devkit todo done 1
    """
    try:
        task = manager.complete(task_id)
        if task:
            print_success(f"任务 '{task.title}' 已完成", title="标记完成")
        else:
            print_error(f"任务不存在: ID {task_id}")
            raise typer.Exit(1)
    except Exception as e:
        print_error(f"操作失败: {e}")
        raise typer.Exit(1)


@app.command(name="undo")
def uncomplete_task(
    task_id: int = typer.Argument(..., help="任务ID"),
):
    """
    将已完成任务标记为待办

    示例:
        devkit todo undo 1
    """
    try:
        task = manager.uncomplete(task_id)
        if task:
            print_success(f"任务 '{task.title}' 已恢复为待办", title="恢复成功")
        else:
            print_error(f"任务不存在: ID {task_id}")
            raise typer.Exit(1)
    except Exception as e:
        print_error(f"操作失败: {e}")
        raise typer.Exit(1)


@app.command(name="delete")
def delete_task(
    task_id: int = typer.Argument(..., help="任务ID"),
    force: bool = typer.Option(False, "--force", "-f", help="强制删除，不确认"),
):
    """
    删除任务

    示例:
        devkit todo delete 1
        devkit todo delete 1 --force
    """
    try:
        task = manager.get(task_id)
        if not task:
            print_error(f"任务不存在: ID {task_id}")
            raise typer.Exit(1)

        if not force:
            confirm = typer.confirm(f"确认删除任务 '{task.title}'？")
            if not confirm:
                print_info("操作已取消")
                raise typer.Exit(0)

        if manager.delete(task_id):
            print_success(f"任务 '{task.title}' 已删除", title="删除成功")
        else:
            print_error("删除失败")
            raise typer.Exit(1)

    except Exception as e:
        print_error(f"操作失败: {e}")
        raise typer.Exit(1)


@app.command(name="clear")
def clear_completed(
    force: bool = typer.Option(False, "--force", "-f", help="强制清除，不确认"),
):
    """
    清除所有已完成任务

    示例:
        devkit todo clear
        devkit todo clear --force
    """
    try:
        stats = manager.get_stats()
        if stats["completed"] == 0:
            print_info("没有已完成的任务需要清除")
            raise typer.Exit(0)

        if not force:
            confirm = typer.confirm(f"确认清除 {stats['completed']} 个已完成任务？")
            if not confirm:
                print_info("操作已取消")
                raise typer.Exit(0)

        count = manager.clear_completed()
        print_success(f"已清除 {count} 个已完成任务", title="清除完成")

    except Exception as e:
        print_error(f"操作失败: {e}")
        raise typer.Exit(1)


@app.command(name="stats")
def show_stats():
    """
    显示任务统计

    示例:
        devkit todo stats
    """
    try:
        stats = manager.get_stats()

        # 计算完成率
        total = stats["total"]
        completed = stats["completed"]
        pending = stats["pending"]
        rate = (completed / total * 100) if total > 0 else 0

        # 创建统计面板
        content = f"""
[bold cyan]总任务数:[/bold cyan]    {total}
[bold yellow]待办任务:[/bold yellow]    {pending}
[bold green]已完成:[/bold green]      {completed}
[bold magenta]完成率:[/bold magenta]      {rate:.1f}%
        """.strip()

        panel = Panel(
            content,
            title="📊  任务统计",
            border_style="blue",
        )
        console.print(panel)

    except Exception as e:
        print_error(f"获取统计失败: {e}")
        raise typer.Exit(1)
