# Claude Code 上下文持久化系统

## 🎯 系统概述

这是一个完整的上下文持久化解决方案，确保 todos 和需求文档在跨对话或对话压缩后仍然保持不丢失。

## 📁 文件结构

```
project/
├── CLAUDE.md                          # 主记忆文件（每次会话自动加载）
├── .claude/
│   ├── settings.json                  # Hook 配置
│   ├── requirements.md                # 需求文档（通过 CLAUDE.md 导入）
│   ├── todos.json                     # Todos 持久化存储
│   ├── context-snapshot.md            # 压缩前的上下文快照
│   ├── README.md                      # 本文件
│   └── hooks/
│       ├── session-start.py           # 会话启动时加载 todos
│       ├── save-todos.py              # TodoWrite 后自动保存
│       ├── pre-compact.py             # 压缩前保存状态
│       └── continue-todos.py          # 自动继续下一个任务
```

## 🔄 工作流程

### 1. 会话启动（SessionStart）
- 触发时机：启动 / 恢复 / clear / compact 后
- 自动读取 `.claude/todos.json`
- 将 todos 注入到 Claude 的上下文
- 提示继续未完成的任务

### 2. 修改 Todos（PostToolUse - TodoWrite）
- 触发时机：每次使用 TodoWrite 工具后
- Hook 1: `save-todos.py` - 自动保存到 JSON 文件
- Hook 2: `continue-todos.py` - 提示继续下一个任务
- 确保实时持久化

### 3. 对话压缩前（PreCompact）
- 触发时机：自动或手动 compact 操作前
- 保存 todos 快照
- 生成上下文快照到 `context-snapshot.md`
- 提示关键信息已保护

### 4. 需求文档（CLAUDE.md）
- 每次会话启动时自动加载
- 使用 `@.claude/requirements.md` 导入需求文档
- 提供项目持续性上下文

## 🚀 使用方法

### 初次设置

1. **编辑需求文档**：
   ```bash
   # 在 .claude/requirements.md 中填写项目需求
   ```

2. **开始使用**：
   - 正常使用 Claude Code
   - Todos 会自动持久化
   - 重启会话时自动恢复

### 日常使用

1. **创建任务**：
   ```
   使用 TodoWrite 工具创建任务
   → 自动保存到 .claude/todos.json
   ```

2. **跨会话恢复**：
   ```
   重启 Claude Code
   → SessionStart hook 自动加载 todos
   → 显示任务列表和状态
   ```

3. **对话压缩**：
   ```
   使用 /compact 或自动压缩
   → PreCompact hook 保存快照
   → 压缩后重启，todos 自动恢复
   ```

## 📊 测试结果

### ✅ 已测试功能

1. **save-todos.py** - ✓ 成功保存 todos 到 JSON
2. **session-start.py** - ✓ 成功加载并显示 todos
3. **pre-compact.py** - ✓ 成功生成上下文快照
4. **continue-todos.py** - ✓ 成功提示继续任务

### 测试示例

```json
# todos.json 示例
{
  "todos": [
    {"content": "测试任务1", "status": "completed", "activeForm": "测试任务1"},
    {"content": "测试任务2", "status": "in_progress", "activeForm": "测试任务2"},
    {"content": "测试任务3", "status": "pending", "activeForm": "测试任务3"}
  ],
  "lastUpdated": "2025-11-06T08:48:36.640916",
  "sessionId": "test-123"
}
```

## 🔧 高级配置

### 修改 Hook 行为

编辑 `.claude/settings.json` 来自定义 hook 配置：

```json
{
  "hooks": {
    "SessionStart": [...],
    "PostToolUse": [...],
    "PreCompact": [...]
  }
}
```

### 禁用特定 Hook

注释掉或删除 settings.json 中对应的 hook 配置。

## 💡 最佳实践

1. **定期更新需求文档**：在 `.claude/requirements.md` 中记录项目变更
2. **主动使用 Todos**：将复杂任务分解为多个 todos
3. **信任持久化系统**：重启会话时，todos 会自动恢复
4. **检查快照文件**：压缩后可查看 `context-snapshot.md` 了解保存的上下文

## 🐛 故障排除

### Todos 没有自动加载

1. 检查 `.claude/todos.json` 是否存在
2. 确认 Python 已安装（`python --version`）
3. 重启 Claude Code 会话

### Hook 不执行

1. 确认 `.claude/settings.json` 配置正确
2. 检查 hook 脚本是否有执行权限
3. 查看 Claude Code 日志

### 编码问题

Windows 用户如果遇到中文乱码：
- 脚本已包含编码修复逻辑
- 确保使用 UTF-8 编码保存文件

## 📚 相关文档

- [Claude Code Hooks 官方文档](https://docs.claude.com/en/docs/claude-code/hooks.md)
- [Claude Code Memory 文档](https://docs.claude.com/en/docs/claude-code/memory.md)

---

*系统版本：1.0*
*创建日期：2025-11-06*
*作者：Claude Code Assistant*
