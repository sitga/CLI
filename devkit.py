#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DevKit CLI - 开发者工具箱

一个功能丰富的命令行工具，提供系统信息查看、文件批量处理和任务管理功能。
技术栈：Python + Typer + Rich

作者：DevKit Team
版本：1.0.0
"""

import sys
from pathlib import Path

# 确保可以导入本地模块
sys.path.insert(0, str(Path(__file__).parent))

from devkit_cli.main import app

if __name__ == "__main__":
    app()
