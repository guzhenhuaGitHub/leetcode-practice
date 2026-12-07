# LeetCode Python 练习

力扣中国站（leetcode.cn）练习仓库。题目按 [解题计划](plan.md) 的专题分类，实现位于 `libs/<category>/problem_<题号>.py`，对应的 Hypothesis 性质测试位于 `tests/<category>/test_<题号>.py`。专题目录使用英文 snake_case：Trie（字典树）为 `trie`，线段树为 `segment_tree`。

专题分类及专题完成状态见 [专题分类](categories.md)；专题题单、练习顺序和题目完成状态见 [解题计划](plan.md)；Plus 题标记 🔒，默认跳过。

## 本地开发

使用 uv 管理环境与依赖。开发解释器为 Python **3.15**，代码最低兼容版本为 **3.10**。

在仓库根目录执行：

```bash
uv sync
C=trie
N=745
uv run python -m pytest -q "tests/${C}/test_${N}.py"
uv run ruff check "libs/${C}/problem_${N}.py" "tests/${C}/test_${N}.py"
uv run mypy "libs/${C}/problem_${N}.py" "tests/${C}/test_${N}.py"
```

将 `C` 替换为当前专题目录名，将 `N` 替换为当前题号。

## 读取官方题面

在 OMP 的 JavaScript Eval 中调用项目脚本，使用已连接的 Chrome Relay：

```javascript
const { readLeetCodeProblem } = await import(`${process.cwd()}/scripts/read_leetcode_problem.mjs`);
const problem = await readLeetCodeProblem(browser, "range-module");
console.log(problem);
```

参数为中国站题目链接中的 slug。结果包含题号、中文标题、官方中文题面 HTML（含示例与约束）、按顺序排列的官方中文解题提示、Python3 初始模板和 Plus 属性。

脚本只读，不生成文件、不提交代码、不查询本人答题状态；结束时关闭自己创建的标签。中文提示从题页读取，不翻译英文提示；资料不完整时报告“源缺失”，不返回猜测内容。页面结构变化可能使提示提取失败。

此脚本依赖 OMP 提供的 `browser`，不能直接用 Node 或 uv 运行；不新增项目依赖。

## 在 VS Code 中使用 Pylance

`uv add pylance` 安装的是 [Lance 数据格式 SDK](https://pypi.org/project/pylance/)，不是微软 Pylance 语言服务。

1. 在 VS Code 中打开仓库根目录，安装并启用 Microsoft [Python](https://marketplace.visualstudio.com/items?itemName=ms-python.python) 与 [Pylance](https://marketplace.visualstudio.com/items?itemName=ms-python.vscode-pylance) 扩展。
2. 执行 `uv sync`，通过 `Python: Select Interpreter` 选择 `.venv/bin/python`；Windows 使用 `.venv/Scripts/python.exe`。`uv run` 不会切换编辑器解释器。
3. 将以下配置合并到工作区 `.vscode/settings.json`，启用基础类型检查和整个工作区的诊断：

```json
{
  "python.languageServer": "Pylance",
  "python.analysis.typeCheckingMode": "basic",
  "python.analysis.diagnosticMode": "workspace"
}
```

打开 Python 文件，检查悬停类型、定义跳转和引用查询；在“输出 → Pylance”查看日志，在“问题”面板查看诊断。导入解析失败时先核对所选解释器。

Pylance 提供编辑期反馈，不替代上述命令行检查，也不读取 `[tool.mypy]` 或 `pydantic.mypy` 插件配置。

参考：[Pylance 官方说明](https://github.com/microsoft/pylance-release)。