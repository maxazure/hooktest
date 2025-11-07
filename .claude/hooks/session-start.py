#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Hook: SessionStart - 在会话启动时自动加载持久化的 todos
触发时机: 会话启动、恢复、clear 或 compact 后
"""

import sys
import json
import io
import os
from pathlib import Path
from datetime import datetime

# 修复Windows控制台编码问题
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def main():
    try:
        # 读取 hook 输入
        input_data = json.load(sys.stdin)
    except json.JSONDecodeError:
        sys.exit(0)

    # 获取项目目录
    project_dir = input_data.get('cwd', '')
    if not project_dir:
        sys.exit(0)

    # 读取持久化的 todos
    todos_file = Path(project_dir) / '.claude' / 'todos.json'

    if not todos_file.exists():
        sys.exit(0)

    try:
        with open(todos_file, 'r', encoding='utf-8') as f:
            todos_data = json.load(f)
    except (json.JSONDecodeError, IOError):
        sys.exit(0)

    todos = todos_data.get('todos', [])

    if not todos:
        sys.exit(0)

    # 统计任务状态
    total = len(todos)
    completed = len([t for t in todos if t.get('status') == 'completed'])
    in_progress = len([t for t in todos if t.get('status') == 'in_progress'])
    pending = len([t for t in todos if t.get('status') == 'pending'])

    # 构建提示信息
    context_lines = [
        "📋 **检测到持久化的待办任务**",
        "",
        f"共 {total} 个任务："
    ]

    if completed > 0:
        context_lines.append(f"  ✓ 已完成: {completed}")
    if in_progress > 0:
        context_lines.append(f"  ⟳ 进行中: {in_progress}")
    if pending > 0:
        context_lines.append(f"  ○ 待处理: {pending}")

    context_lines.append("")
    context_lines.append("**任务列表：**")

    for i, todo in enumerate(todos, 1):
        status_icon = {
            'completed': '✓',
            'in_progress': '⟳',
            'pending': '○'
        }.get(todo.get('status'), '?')

        content = todo.get('content', '未知任务')
        context_lines.append(f"{i}. [{status_icon}] {content}")

    context_lines.append("")

    # 如果有进行中的任务，提示继续
    if in_progress > 0:
        in_progress_task = next((t for t in todos if t.get('status') == 'in_progress'), None)
        if in_progress_task:
            context_lines.append(f"**请继续处理进行中的任务：** 「{in_progress_task.get('content')}」")
    elif pending > 0:
        pending_task = next((t for t in todos if t.get('status') == 'pending'), None)
        if pending_task:
            context_lines.append(f"**建议开始处理待办任务：** 「{pending_task.get('content')}」")

    context_lines.append("")
    context_lines.append("💡 请使用 TodoWrite 工具来恢复和更新这些任务。")

    # 输出结果
    response = {
        "decision": "allow",
        "additionalContext": "\n".join(context_lines)
    }

    print(json.dumps(response, ensure_ascii=False))

if __name__ == '__main__':
    main()
