#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Hook: 在完成Todo任务后自动继续执行下一个任务
事件: PostToolUse (TodoWrite)
"""

import sys
import json
import io

# 修复Windows控制台编码问题
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def main():
    # 读取stdin中的JSON数据
    try:
        input_data = json.load(sys.stdin)
    except json.JSONDecodeError:
        sys.exit(0)

    # 提取todos数组
    tool_input = input_data.get('tool_input', {})
    todos = tool_input.get('todos', [])

    if not todos:
        sys.exit(0)

    # 统计任务状态
    completed_tasks = [t for t in todos if t.get('status') == 'completed']
    pending_tasks = [t for t in todos if t.get('status') == 'pending']
    in_progress_tasks = [t for t in todos if t.get('status') == 'in_progress']

    # 如果有已完成的任务且还有待处理的任务
    if completed_tasks and pending_tasks:
        next_task = pending_tasks[0].get('content', '')
        if next_task:
            response = {
                "decision": "allow",
                "additionalContext": f"任务已完成。接下来请继续执行待处理的任务：「{next_task}」。请将该任务标记为in_progress并开始执行。"
            }
            print(json.dumps(response, ensure_ascii=False))
            sys.exit(0)

    # 如果所有任务都已完成
    if completed_tasks and not pending_tasks and not in_progress_tasks:
        response = {
            "decision": "allow",
            "additionalContext": "所有待办任务已完成！"
        }
        print(json.dumps(response, ensure_ascii=False))

if __name__ == '__main__':
    main()
