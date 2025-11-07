#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Hook: PreCompact - 在对话压缩前保存关键上下文
触发时机: 自动或手动 compact 操作之前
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

    project_dir = input_data.get('cwd', '')
    matcher = input_data.get('matcher', 'unknown')  # 'auto' or 'manual'

    if not project_dir:
        sys.exit(0)

    # 读取当前 todos
    todos_file = Path(project_dir) / '.claude' / 'todos.json'
    todos_data = {'todos': []}

    if todos_file.exists():
        try:
            with open(todos_file, 'r', encoding='utf-8') as f:
                todos_data = json.load(f)
        except (json.JSONDecodeError, IOError):
            pass

    todos = todos_data.get('todos', [])

    # 创建上下文快照
    snapshot_lines = [
        "# 上下文快照 - 对话压缩前",
        "",
        f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"**压缩类型**: {'自动' if matcher == 'auto' else '手动'}",
        f"**会话ID**: {input_data.get('session_id', '未知')}",
        "",
        "---",
        "",
        "## 待办任务状态",
        ""
    ]

    if todos:
        total = len(todos)
        completed = len([t for t in todos if t.get('status') == 'completed'])
        in_progress = len([t for t in todos if t.get('status') == 'in_progress'])
        pending = len([t for t in todos if t.get('status') == 'pending'])

        snapshot_lines.append(f"**总计**: {total} 个任务")
        snapshot_lines.append(f"- ✓ 已完成: {completed}")
        snapshot_lines.append(f"- ⟳ 进行中: {in_progress}")
        snapshot_lines.append(f"- ○ 待处理: {pending}")
        snapshot_lines.append("")
        snapshot_lines.append("### 详细任务列表")
        snapshot_lines.append("")

        for i, todo in enumerate(todos, 1):
            status = todo.get('status', 'unknown')
            content = todo.get('content', '未知任务')
            status_icon = {'completed': '✓', 'in_progress': '⟳', 'pending': '○'}.get(status, '?')
            snapshot_lines.append(f"{i}. **[{status_icon} {status}]** {content}")
    else:
        snapshot_lines.append("*当前没有待办任务*")

    snapshot_lines.extend([
        "",
        "---",
        "",
        "## 重要提示",
        "",
        "- 此快照在对话压缩前自动生成",
        "- Todos 已持久化到 `.claude/todos.json`",
        "- 压缩后会话重启时，todos 会自动从文件加载",
        "- 需求文档始终通过 `CLAUDE.md` 自动加载",
        "",
        "**压缩后的操作建议**：",
        "1. 使用 TodoWrite 工具恢复 todos 到内存",
        "2. 检查 `.claude/requirements.md` 确认需求",
        "3. 继续未完成的任务",
    ])

    # 保存快照
    snapshot_file = Path(project_dir) / '.claude' / 'context-snapshot.md'
    snapshot_file.parent.mkdir(parents=True, exist_ok=True)

    try:
        with open(snapshot_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(snapshot_lines))
    except IOError:
        pass

    # 构建给 Claude 的提示
    context_lines = [
        "⚠️ **对话即将压缩**",
        "",
        "关键信息已保存：",
        f"- Todos 持久化到 `.claude/todos.json` ({len(todos)} 个任务)",
        "- 上下文快照保存到 `.claude/context-snapshot.md`",
        "- 需求文档在 `.claude/requirements.md` (通过 CLAUDE.md 自动加载)",
        "",
        "**压缩后无需担心**：所有关键信息会在会话重启时自动恢复。"
    ]

    # 输出结果
    response = {
        "decision": "allow",
        "additionalContext": "\n".join(context_lines)
    }

    print(json.dumps(response, ensure_ascii=False))

if __name__ == '__main__':
    main()
