#!/usr/bin/env python3
"""
devkit-cli 安装脚本

使用方法:
    pip install -e .
    或者
    python setup.py install
"""

from setuptools import setup, find_packages

setup(
    name="devkit-cli",
    version="1.0.0",
    author="Developer",
    description="开发者工具包命令行工具 - Python + Typer + Rich",
    long_description=open("README.md", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    packages=find_packages(),
    install_requires=[
        "typer>=0.9.0",
        "rich>=13.0.0",
        "psutil>=5.9.0",
    ],
    entry_points={
        "console_scripts": [
            "devkit-cli = main:app",
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
)
