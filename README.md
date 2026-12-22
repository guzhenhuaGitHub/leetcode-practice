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

参数为中国站题目链接中的 slug。结果包含题号、中文标题、官方中文题面 HTML（含示例与约束）、按顺序排列的官方中文解题提示、Python3 初始模板、中文难度 `difficulty`（简单／中等／困难）和 Plus 属性。难度缺失或无法识别时报告“源缺失”。

脚本只读，不生成文件、不提交代码、不查询本人答题状态；题面请求及响应读取限时 10 秒，结束时关闭自己创建的标签。中文提示从题页读取，不翻译英文提示；资料不完整时报告“源缺失”，不返回猜测内容。页面结构变化可能使提示提取失败。

此脚本依赖 OMP 提供的 `browser`，不能直接用 Node 或 uv 运行；不新增项目依赖。

建题时原样保留官方 Python 模板及其注释、节点定义注释和方法文档字符串；仅补充本地运行所需的导入、缺失的类型注解与空方法的 `pass`，完整规则见 `AGENTS.md`。对于题目已提供 `TreeNode` 的二叉树题，本地运行与测试使用 `libs/binary_tree/tree_node.py` 中的同接口支持实现，题目文件独立导入该类型，不重复定义实际的节点类。

## 提交判题

仅在明确授权提交后，在仓库根目录的 OMP JavaScript Eval 中调用：

```javascript
const { submitLeetCodeProblem } = await import(`${process.cwd()}/scripts/submit_leetcode_problem.mjs`);
const result = await submitLeetCodeProblem(browser, "minimum-number-of-refueling-stops", "libs/greedy/problem_871.py");
console.log(result);
```

三个参数分别为 OMP 的 `browser`、题目 slug 和 Python 文件路径。脚本复用 Chrome Relay 登录态，通过 `uv run python` 的 AST 提取代码，删除文件头题面文档字符串和整个顶层 `if __name__ == "__main__":` 块；不执行或修改源文件，保留官方模板注释、其他必要导入、辅助类和题目类。

脚本另外剥离顶层独立的 `from libs.binary_tree.tree_node import TreeNode` 导入，不提交本地支持模块；此时提交代码依赖目标题目的运行环境提供 `TreeNode`。这是本地支持与线上类型之间的切换，不删除官方模板中的节点定义注释，也不处理任意写法的导入。

提交前核对登录态、文件题号与目标题目及 Python3 支持。只发送一次提交请求，取得 ID 后查询该次判题；返回官方结果字段及 `submission_id`、详情 `url`、`timedOut`。只有最终 `status_msg = "Accepted"` 才算通过，HTTP 200 不等于 AC。

判题最多等待 60 秒，包括最后一次查询请求；总时限耗尽时返回最近状态和 `timedOut: true`。总时限内的网络错误仍抛出异常；取得 ID 后的异常携带 `submissionId` 和 `url`，提交响应不明时须核对记录，不得直接重跑。接口变动时报错，不猜测新接口或自动重投；脚本关闭自有标签，不更新练习计划。

两个脚本关闭自有标签失败时，在返回结果或原始异常上附加 `cleanupWarning`，不覆盖已取得的题面、判题结果或原始错误；须报告该警告，标签可能仍然打开，不因此重投。

## 定位题目与推进计划

在 OMP JavaScript Eval 中调用 `scripts/practice_plan.mjs`：

```javascript
const { resolvePracticeTarget, getNextPracticeTarget, advancePracticePlan } =
    await import(`${process.cwd()}/scripts/practice_plan.mjs`);
const target = resolvePracticeTarget(planText, "124");
const progress = advancePracticePlan(planText, categoriesText, target.id, result);
console.log(progress.next);
```

`planText`、`categoriesText` 为当前工作区文件内容，`result` 为该题本次提交脚本的返回值。无参数定位当前专题首道未完成、非 Plus 题；当前专题已完成时返回 `null`，可用 `getNextPracticeTarget(planText)` 接续其后已规划的专题。显式题号必须唯一，允许重新提交已完成题及明确指定的 Plus 题；非法参数、缺失题目或未配置的专题目录报错，不回退选题。

只有 `finished = true`、`state = "SUCCESS"`、`status_msg = "Accepted"` 且 `timedOut = false` 才生成进度更新。返回 `planText`、`categoriesText`、`topicCompleted`、`next`；勾选题目，专题完成时同步分类标记。仅提交当前专题题目时推进下一题／专题导航；其他专题新完成时只更新完成状态，已完成专题的历史状态行保持不变。重复推进同一题保持幂等。

脚本不写文件、不提交 Git；调用方核对输入仍是当前文件版本后应用返回文本，检查与选择性提交仍按 `AGENTS.md` 执行。专题目录对应关系维护在脚本中，新专题使用前须补充映射。

## 批量核对候选题账号状态

```javascript
const { readLeetCodeAccountStatus } =
    await import(`${process.cwd()}/scripts/read_leetcode_account_status.mjs`);
const account = await readLeetCodeAccountStatus(browser, [
    { id: "841", slug: "keys-and-rooms" },
    { id: "133", slug: "clone-graph" },
]);
console.log(account.questions);
```

使用本人已登录 Chrome Relay，先确认登录，再一次性查询全部候选题。按输入顺序返回 `{ id, slug, title, status, isPaidOnly }`；`status` 保留 `null`、`"ac"`、`"notac"`，不自行过滤或推断。任何题号不匹配、字段缺失或请求失败都会报错，不返回部分结果。制定计划时排除 `status = "ac"` 和 Plus 题。

请求及响应读取限时 10 秒，始终关闭自有标签；清理失败附加 `cleanupWarning`，不覆盖结果或原始错误。脚本只读，不提交题目、不修改计划、不导出凭据。

两个新脚本的回归检查：

```bash
uv run python -m pytest -q scripts/tests/test_practice_plan.py scripts/tests/test_read_leetcode_account_status.py
uv run ruff check scripts/tests/test_practice_plan.py scripts/tests/test_read_leetcode_account_status.py
uv run mypy scripts/tests/test_practice_plan.py scripts/tests/test_read_leetcode_account_status.py
```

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