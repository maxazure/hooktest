#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Hook: PostToolUse (TodoWrite) - 自动保存 todos 到持久化文件
触发时机: TodoWrite 工具执行完成后
"""

import sys
import json
import io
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

    # 获取项目目录和 todos
    project_dir = input_data.get('cwd', '')
    tool_input = input_data.get('tool_input', {})
    todos = tool_input.get('todos', [])

    if not project_dir:
        sys.exit(0)

    # 准备保存数据
    todos_data = {
        'todos': todos,
        'lastUpdated': datetime.now().isoformat(),
        'sessionId': input_data.get('session_id', None)
    }

    # 保存到文件
    todos_file = Path(project_dir) / '.claude' / 'todos.json'
    todos_file.parent.mkdir(parents=True, exist_ok=True)

    try:
        with open(todos_file, 'w', encoding='utf-8') as f:
            json.dump(todos_data, f, ensure_ascii=False, indent=2)
    except IOError as e:
        # 保存失败时提醒
        response = {
            "decision": "allow",
            "additionalContext": f"⚠️ Todos 持久化失败: {str(e)}"
        }
        print(json.dumps(response, ensure_ascii=False))
        sys.exit(0)

    # 静默成功（不输出信息以避免干扰）
    # 只在首次保存时提示一次
    if not todos_file.exists() or todos_file.stat().st_size == 0:
        response = {
            "decision": "allow",
            "additionalContext": "✓ Todos 已持久化到 .claude/todos.json"
        }
        print(json.dumps(response, ensure_ascii=False))

if __name__ == '__main__':
    main()
