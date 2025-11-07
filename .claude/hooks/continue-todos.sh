#!/bin/bash

# Hook: 在完成Todo任务后自动继续执行下一个任务
# 事件: PostToolUse (TodoWrite)

# 读取stdin中的JSON数据
input=$(cat)

# 提取todos数组
todos=$(echo "$input" | jq -r '.tool_input.todos // []')

# 检查是否有已完成的任务
completed_count=$(echo "$todos" | jq '[.[] | select(.status == "completed")] | length')

# 检查是否有待处理的任务
pending_count=$(echo "$todos" | jq '[.[] | select(.status == "pending")] | length')

# 如果有已完成的任务且还有待处理的任务，提示Claude继续
if [ "$completed_count" -gt 0 ] && [ "$pending_count" -gt 0 ]; then
    # 获取第一个待处理任务的内容
    next_task=$(echo "$todos" | jq -r '[.[] | select(.status == "pending")] | .[0].content // ""')

    if [ -n "$next_task" ]; then
        # 返回JSON，提示Claude继续执行下一个任务
        cat <<EOF
{
  "decision": "allow",
  "additionalContext": "任务已完成。接下来请继续执行待处理的任务：「${next_task}」。请将该任务标记为in_progress并开始执行。"
}
EOF
    fi
fi

# 如果所有任务都已完成
if [ "$completed_count" -gt 0 ] && [ "$pending_count" -eq 0 ]; then
    in_progress_count=$(echo "$todos" | jq '[.[] | select(.status == "in_progress")] | length')
    if [ "$in_progress_count" -eq 0 ]; then
        cat <<EOF
{
  "decision": "allow",
  "additionalContext": "所有待办任务已完成！"
}
EOF
    fi
fi
