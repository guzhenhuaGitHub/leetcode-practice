# Repository Guidelines

## Project Overview

Python 力扣中国站（leetcode.cn）练习仓库。保持解题代码直接、可读，不引入未需要的服务层或框架。

## Practice Plan

- 专题分类及专题完成状态维护在根目录 [categories.md](categories.md)；练习顺序、题目完成状态和 Plus 标记维护在 [plan.md](plan.md)，不在本文件或 `README.md` 重复题单。
- “继续下一题”时先读取 `plan.md`，按当前专题顺序选择第一道未完成、非 Plus 的题；完成状态待核对时先查已有记录或本人账号，不臆测。
- Plus 题使用 🔒 标记，默认跳过；只有用户明确要求时才创建或练习。
- 新开专题从 `categories.md` 选择，只在 `plan.md` 追加计划；专题使用二级标题，阶段使用有序列表，题目使用嵌套的无序 checkbox 列表，不使用三级标题。题目经用户确认完成、LeetCode 提交通过或该题相关测试通过后更新 checkbox 和下一题提示，空模板不算完成。专题计划中的非 Plus 题全部完成后，在 `categories.md` 勾选该专题。
- 创建专题计划时，先按下文“LeetCode 答题状态与提交记录”规则查询拟纳入题单的所有题目的本人账号状态及 Plus 属性，取得完整结果后再写入 `plan.md` 的 checkbox 和 🔒 标记，并更新下一题提示；`status = "ac"` 的非 Plus 题标记 `[x]`，确认未通过的题标记 `[ ]`，Plus 题按上述默认跳过规则处理。未登录、查询失败或字段缺失时，不推断完成状态或 Plus 属性，不用猜测的标记发布计划。

### LeetCode 答题状态与提交记录

- 创建专题计划，或用户要求查看本人答题状态、提交记录或同步进度时，先读取 `skill://omp-browser-relay`，使用本人已登录的 Chrome；不以公开题面或无登录态请求推断账号状态。
- 用 `browser.open({ name, url: "https://leetcode.cn/problemset/", app: "relay" })` 打开自有标签。查询范围限于用户指定题目、`plan.md` 的当前专题或正在创建的专题题单。
- 在该站标签内用 `tab.evaluate` 发起同源只读 `POST /graphql/`，使用 `credentials: "same-origin"` 和 JSON 请求体 `{ query }`。先确认 `userStatus.isSignedIn = true`，再按题目链接中的 `titleSlug` 查询 `questionFrontendId`、`status`、`isPaidOnly`；多题用 GraphQL 别名一次读取。
- `status = "ac"` 表示本人账号已通过；`isPaidOnly = true` 表示 Plus，按题单规则默认跳过。未登录、请求失败或字段缺失不能当作“未做”。
- 查看提交记录时，从目标题页的“提交记录”入口或已发现的本人提交详情 URL 读取，按需核对结果、提交时间和语言。查找已有标签时，先过滤 leetcode.cn 的目标页面；不猜提交 ID 或未验证的记录接口。区分“曾经通过”与“最新提交结果”。
- 题目进度仍只维护在 `plan.md`，不在本文件复制记录。账号已通过、仓库已有实现、本地测试通过分别取证，不能互相代替。

## New Problem Files

- 仅创建用户指定的题目档案，不提前创建后续题目，也不覆盖已有文件。
- 按 `plan.md` 中题目所属专题确定 `<category>`，使用英文 snake_case 目录名；当前 Trie（字典树）为 `trie`，线段树为 `segment_tree`。实现和测试使用相同分类，不因题目涉及多个标签而复制文件。
- 先核对题目描述、输入约束、返回规则和提交接口，再按下文测试约定编写 PBT。
- 在 `problem_<题号>.py` 文件头用模块文档字符串复制 leetcode.cn 官方中文题面：题号、标题、完整描述、输入输出要求、约束、全部示例及其解释，并附中国站题目链接；还须获取并按官方顺序收录题目提供的全部官方中文解题提示（tips / hints），与题面中的约束“提示”分开列出。接口返回英文提示时，继续查找中国站提供的官方中文版本，不直接收录英文或自行翻译；无法获取官方中文提示时如实报告源缺失，题目未提供提示时不自行编造。不使用英文题面或自行翻译；除官方解题提示外，不混入题解或自行补充的解释。
- 后续创建题目档案时，在 OMP JavaScript Eval 中调用 `scripts/read_leetcode_problem.mjs` 的 `readLeetCodeProblem(browser, titleSlug)` 获取官方中文题面、中文解题提示、Python3 初始模板和 Plus 属性；调用方式见 `README.md`。脚本使用 Chrome Relay，只读且自动关闭自有标签；源缺失时如实报告，不用英文提示或自行翻译替代。答题状态与提交记录仍按上文独立核对。
- 新建题目时复制题目提供的 Python 初始模板；仅补充本地运行所需的标准库导入，或使用等价的内置类型注解。仅创建练习档案时，空方法体使用 `pass`，不写解题逻辑；参考模型仅放在测试文件。
- 实现缺失时如实报告该题测试的失败原因，不用跳过、预期失败标记或替身掩盖缺失，不宣称实现已验证或 TDD Red 阶段已完成。
- `main.py` 只是问候脚本，不是题目实现的统一入口。

## Key Directories

- `libs/<category>/problem_<题号>.py`：按专题分类的可导入题目实现；分类目录包含 `__init__.py`。
- `tests/<category>/test_<题号>.py`：同专题下对应题目的测试。
- `.venv/`：uv 管理的本地环境；缓存与依赖目录不纳入源码修改。

## Development Commands

在仓库根目录执行；先将 `C` 设为当前专题目录名，将 `N` 设为当前题号。

```bash
C=trie
N=720
uv sync                                     # 安装锁定依赖，默认包含 dev 组
uv run python -m pytest -q "tests/${C}/test_${N}.py" # 当前题完整相关测试集
uv run ruff check libs tests main.py         # lint
uv run mypy libs tests main.py               # 类型检查
uv run python -m "libs.${C}.problem_${N}"     # 仅在模块提供可运行示例时执行
```

测试和检查工具使用 `uv add --dev`。修改开发依赖时同步更新 `pyproject.toml` 与 `uv.lock`。没有单独的构建流程，不额外引入。

## Code Conventions & Common Patterns

- 生产代码只使用 Python 内置功能和标准库，必须可直接提交到 LeetCode；第三方依赖仅用于测试和开发工具。
- 类名用 PascalCase，字段和内部方法用 snake_case；实现与测试保留题目要求的类名、方法名和签名。
- 使用类型注解；在 `__init__` 中初始化实例的可变状态，避免共享类属性或可变默认参数。
- 输入、返回值和失败行为遵循题目契约，不擅自增加题目约束之外的校验。
- 只修改授权范围；测试任务不修改生产实现，也不顺手更改无关输出。

## Important Files

- `pyproject.toml`：依赖、Ruff、mypy 与 pytest 配置；pytest 的 `pythonpath = ["."]` 支持根目录模块导入。
- `uv.lock`：可重复安装的依赖版本。
- `.python-version`：开发解释器选择。
- `.envrc`：本地 direnv 环境入口，被 Git 忽略。

## Runtime/Tooling Preferences

开发解释器固定为 Python **3.15**，最低兼容版本为 **>=3.10**。不要无授权提高最低版本。

使用 **uv** 管理依赖和环境，运行命令优先 `uv run`。不依赖未在仓库定义的本地 helper。

### Python Language Service

- Python 语言服务可用时，优先用其查定义、引用、类型和重命名；修改符号前查引用，修改后查看受影响文件的诊断。不可用时如实说明。
- 编辑期诊断不替代 Ruff、mypy 或 pytest。Pylance 安装、解释器选择及同名包区别见 `README.md`。

## Testing & QA

- 编写或修改测试必须采用 Hypothesis PBT，用独立参考模型验证用户可观察行为，不测试源码文本或内部结构。每个样例使用独立状态。
- 生成策略显式使用题目给定的完整合法范围，不擅自缩小数量、长度等上下限；总长度等关联约束通过预算分配保证，不独立放大各字段后再过滤非法样例。
- 随机样例兼顾成功、失配、共享前缀和候选竞争等行为。每项题目约束的上下界及关键关联边界用 PBT 的 `@example` 固定覆盖，不另写普通参数化测试。
- 默认配置 `max_examples=100`、`derandomize=True`。
- 保留正确断言和回归边界；失败时修复授权范围内的根因，不改变参考模型来迎合实现。
- 实现性修改遵循 Red → Green → Refactor；各阶段运行该题完整相关测试集。回归测试需覆盖复现场景和触发边界；不能用静态检查代替实际测试。
- 交付时说明实际运行的检查与结果；未运行的检查不能声称通过。
