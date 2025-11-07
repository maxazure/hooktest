# Claude Code 项目记忆

此文件在每个会话启动时自动加载，确保上下文持续性。

## 项目信息

**项目名称**: hooktest
**工作目录**: D:\projects\hooktest

## 需求文档

@.claude/requirements.md

## 重要提示

- Todos 会在会话启动时自动从 `.claude/todos.json` 加载
- 在对话压缩前，关键信息会自动保存到 `.claude/context-snapshot.md`
- 修改需求文档请编辑 `.claude/requirements.md`
- 使用 `/memory` 命令查看或编辑此文件

## 约定

- 所有 todos 修改会自动持久化到文件系统
- 跨会话时，上一个会话的 todos 会自动恢复
- 对话压缩不会丢失重要上下文
