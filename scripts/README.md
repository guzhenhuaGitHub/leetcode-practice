# 脚本用法

本文件维护脚本接口与调用示例；项目行为规则见 [AGENTS.md](../AGENTS.md)。

- **运行位置**：仓库根目录。
- **浏览器环境**：OMP JavaScript Eval 的 `browser` 与 Chrome Relay。
- **标签清理**：关闭自有标签；失败时附加 `cleanupWarning`，保留原始结果或异常。

## 单题检查

环境准备见 [根 README](../README.md#本地开发)。单题检查：

```bash
uv run python scripts/check_problem.py fenwick_tree 1649
```

- **参数**：专题英文 snake_case、正整数题号。
- **执行**：使用当前 Python 环境，并行运行该题 pytest、Ruff、mypy 和存在的顶层 main，结果固定按此顺序返回。每项独立限时 30 秒；失败或超时不取消其余检查。
- **返回**：JSON 包含整体 `success`；`checks` 中每项包含 `name`、`status`、`returncode`、`stdout`、`stderr`。无 main 时状态为 `not_applicable`。

| 退出码 | 含义 |
|---|---|
| `0` | 全部适用检查成功 |
| `1` | 有失败或超时 |
| `2` | 参数错误或文件缺失 |

## 读取官方题面

```javascript
const { readLeetCodeProblem } = await import(`${process.cwd()}/scripts/read_leetcode_problem.mjs`);
const problem = await readLeetCodeProblem(browser, "range-module");
console.log(problem);
```

- **参数**：中国站题目 slug。
- **返回**：题号、中文标题、官方中文题面 HTML、中文解题提示、Python3 初始模板、中文 `difficulty` 和 Plus 属性。
- **限制**：只读，不查询账号；请求与响应读取限时 10 秒。资料不完整时报“源缺失”。

## 提交判题

```javascript
const { submitLeetCodeProblem } = await import(`${process.cwd()}/scripts/submit_leetcode_problem.mjs`);
const result = await submitLeetCodeProblem(
    browser,
    "minimum-number-of-refueling-stops",
    "libs/greedy/problem_871.py",
);
console.log(result);
```

- **参数**：`browser`、题目 slug、Python 源文件路径。
- **执行**：每次调用产生一次真实提交。代码提取和平台类型切换遵循项目规则，不修改源文件。
- **返回**：官方结果字段，以及 `submission_id`、详情 `url`、`timedOut`。
- **时限**：判题最多等待 60 秒；超时返回最近状态。

异常信息：

- 未超出总时限的网络错误抛出异常。
- 取得 ID 后的异常附带 `submissionId`、`url`。
- 请求已尝试时附带 `submissionAttempted`。

## 提交工作流

在一次 Eval 中调用，完整结果留在变量里，只打印摘要：

```javascript
const { runSubmitWorkflow, summarizeSubmitWorkflow } =
    await import(`${process.cwd()}/scripts/submit_workflow.mjs`);
const workflow = await runSubmitWorkflow(browser, "");
console.log(summarizeSubmitWorkflow(workflow));
```

- 每次调用最多提交一次；非最终 AC 不运行后续检查或读取。
- AC 后并行运行原单题检查与下一题资料准备，失败分别返回 `error`，互不取消；成功与失败路径均保留 `cleanupWarning`。
- 下一题实现与测试文件都存在时跳过远端读取，`problem` 返回 `{ existing: true }`，摘要保留该标记；只存在一个或都不存在时仍读取官方题面。
- 返回 `target`、原始 `verdict`、`next`、仅含变化文本的 `updates`、`check`、下一题 `problem`（完整题面、已有档案标记或错误）。
- 无参数且当前专题完成时不提交，仅准备后续题资料。
- `check` 包含整体结果、各项状态和 `detailsPath`；完整日志保存在系统临时目录的独立 `checks.json` 中。
- pytest摘要在可识别时包含 `counts`，最多列出3个 `failedTests`（每个最多120字符）；失败或超时项包含最多240字符的 `diagnostic`。无法识别的统计不猜测，完整日志保持原样。
- 不写进度、不提交 Git、不创建题目文件。当前题复查用 `checkPracticeProblem(workflow.target)`，下一题档案验证用 `checkPracticeProblem(workflow.next)`；均只打印返回的摘要，无需重复提交。
- 摘要保留判题语言（`lang`、`pretty_lang`）及判题／题面清理警告，不包含题面、进度全文或检查日志；需要失败详情时读取 `detailsPath`。

## 定位题目与推进计划

### 只读定位

此示例可独立运行：

```javascript
const { readFileSync } = await import("node:fs");
const { getPracticePlanPaths, resolvePracticeTarget, getNextPracticeTarget } =
    await import(`${process.cwd()}/scripts/practice_plan.mjs`);
const indexText = readFileSync("plan.md", "utf8");
const plansByPath = Object.fromEntries(
    getPracticePlanPaths(indexText).map(path => [path, readFileSync(path, "utf8")]),
);
const target = resolvePracticeTarget(indexText, plansByPath);
console.log(target ?? getNextPracticeTarget(indexText, plansByPath));
```

- `getPracticePlanPaths`：返回根索引登记的路径。
- `resolvePracticeTarget`：第三个参数可指定题号；无参数按当前专题定位，无当前待提交题时返回 `null`。
- `getNextPracticeTarget`：查询后续目标。
- 输入缺失、格式错误或目标不唯一时抛错。

### 判题后的进度预览

以下代码只定义函数。取得真实判题结果后，传入该次提交的题号和原始结果；不自动提交，也不写文件：

```javascript
async function previewPracticeProgress(problemId, result) {
    const { readFileSync } = await import("node:fs");
    const { getPracticePlanPaths, resolvePracticeTarget, advancePracticePlan } =
        await import(`${process.cwd()}/scripts/practice_plan.mjs`);
    const indexText = readFileSync("plan.md", "utf8");
    const plansByPath = Object.fromEntries(
        getPracticePlanPaths(indexText).map(path => [path, readFileSync(path, "utf8")]),
    );
    const categoriesText = readFileSync("categories.md", "utf8");
    const target = resolvePracticeTarget(indexText, plansByPath, problemId);
    const progress = advancePracticePlan(
        indexText, plansByPath, categoriesText, target.id, result,
    );
    console.log(progress.next);
    return progress;
}
```

`advancePracticePlan` 的结果入参必须同时满足：

- `finished = true`
- `state = "SUCCESS"`
- `status_msg = "Accepted"`
- `timedOut = false`

返回内容：

- 更新文本：`indexText`、`plansByPath`、`categoriesText`。
- 衔接信息：`topicCompleted`、`next`。

函数不写文件、不提交 Git。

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

- **执行**：先确认登录，再批量查询；请求与响应读取限时 10 秒。
- **返回**：按输入顺序返回 `{ id, slug, title, status, isPaidOnly }`。`status` 保留 `null`、`"ac"`、`"notac"`，不自动过滤。
- **失败**：题号不匹配、字段缺失或请求失败时抛错，不返回部分结果。

## 脚本回归

在对应文件范围运行，例如：

```bash
uv run python -m pytest -q scripts/tests/test_check_problem.py
uv run ruff check scripts/check_problem.py scripts/tests/test_check_problem.py
uv run mypy scripts/check_problem.py scripts/tests/test_check_problem.py
```

对应回归文件如下，路径均相对于仓库根目录：

| 脚本 | 回归测试 |
|---|---|
| `scripts/check_problem.py` | `scripts/tests/test_check_problem.py` |
| `scripts/submit_workflow.mjs` | `scripts/tests/test_submit_workflow.py` |
| `scripts/read_leetcode_problem.mjs` | `scripts/tests/test_read_leetcode_problem.py` |
| `scripts/submit_leetcode_problem.mjs` | `scripts/tests/test_submit_leetcode_problem.py` |
| `scripts/practice_plan.mjs` | `scripts/tests/test_practice_plan.py` |
| `scripts/read_leetcode_account_status.mjs` | `scripts/tests/test_read_leetcode_account_status.py` |
