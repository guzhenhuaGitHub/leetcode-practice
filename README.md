# LeetCode Python 练习

Python 力扣中国站（leetcode.cn）练习仓库。实现位于 `libs/`，测试位于 `tests/`。

## 文档入口

- [项目规则](AGENTS.md)：建题、提交、验证与兼容目标。
- [练习计划](plan.md)：当前专题、下一题及专题目录。
- [专题分类](categories.md)：专题分类与完成状态。
- [脚本用法](scripts/README.md)：脚本接口、调用示例与检查入口。

## 本地开发

在仓库根目录同步环境：

```bash
uv sync
```

- 开发环境与提交代码的版本约束见 [项目规则](AGENTS.md#环境与依赖)。
- 单题检查见 [脚本用法](scripts/README.md#单题检查)。

## 在 VS Code 中使用 Pylance

> `uv add pylance` 安装的是 [Lance 数据格式 SDK](https://pypi.org/project/pylance/)，不是微软 Pylance 语言服务。

### 扩展与解释器

1. 在 VS Code 中打开仓库根目录，安装并启用 Microsoft [Python](https://marketplace.visualstudio.com/items?itemName=ms-python.python) 与 [Pylance](https://marketplace.visualstudio.com/items?itemName=ms-python.vscode-pylance) 扩展。
2. 同步环境后，通过 `Python: Select Interpreter` 选择 `.venv/bin/python`；Windows 使用 `.venv/Scripts/python.exe`。`uv run` 不会切换编辑器解释器。

### 工作区配置

将以下配置合并到 `.vscode/settings.json`，启用基础类型检查和整个工作区的诊断：

```json
{
  "python.languageServer": "Pylance",
  "python.analysis.typeCheckingMode": "basic",
  "python.analysis.diagnosticMode": "workspace"
}
```

### 查看诊断

- 打开 Python 文件，检查悬停类型、定义跳转和引用查询。
- 在“输出 → Pylance”查看日志，在“问题”面板查看诊断。
- 导入解析失败时，先核对所选解释器。

Pylance 提供编辑期反馈，不替代 [单题检查](scripts/README.md#单题检查)，也不读取 `[tool.mypy]` 或 `pydantic.mypy` 插件配置。

参考：[Pylance 官方说明](https://github.com/microsoft/pylance-release)。