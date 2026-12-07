# Repository Guidelines

Python 力扣中国站（leetcode.cn）练习仓库。解题代码保持直接、可读，不引入不必要的框架。

写入或修改 Markdown 文件时，表述应言简意赅，避免重复和赘述，保留必要信息与约束。

## 练习计划

- `categories.md` 维护专题分类及完成状态；`plan.md` 维护题目顺序、完成状态和 Plus 标记，不在其他文件重复题单。
- “继续下一题”按当前专题顺序选择首道未完成、非 Plus 题，只读计划，不重新查询账号。“完成状态待核对”不阻断创建档案，也不代表账号未通过；Plus 属性缺失时报告资料缺失，不猜测。
- Plus 题用 🔒 标记，默认跳过且不勾选；仅用户明确要求时练习。
- 新专题从 `categories.md` 选择，在 `plan.md` 追加：专题用二级标题，阶段用有序列表，题目用嵌套 checkbox，不用三级标题。
- 用户确认完成、账号提交通过或相关测试通过后，更新 checkbox 和下一题提示；空模板不算完成。专题全部非 Plus 题完成后，勾选 `categories.md`。

### 账号查询

- 仅制定专题计划或用户明确要求查看答题状态、提交记录、同步进度时查询；选题和创建档案不触发查询。
- 制定计划须一次核对全部拟纳入题目的账号状态和 Plus 属性，取得完整结果后再写计划。非 Plus 题 `status = "ac"` 标 `[x]`，确认未通过标 `[ ]`；未登录、请求失败或字段缺失时，不推断、不发布猜测标记。
- 先读 `skill://omp-browser-relay`，使用本人已登录 Chrome 打开自有标签：`browser.open({ name, url: "https://leetcode.cn/problemset/", app: "relay" })`。范围限用户指定题目或当前／新建专题。
- 在站内用 `tab.evaluate` 同源只读 `POST /graphql/`，设置 `credentials: "same-origin"`，JSON 请求体为 `{ query }`。先确认 `userStatus.isSignedIn = true`，再按题目链接的 `titleSlug` 查询 `questionFrontendId`、`status`、`isPaidOnly`；多题用别名批量查询。`isPaidOnly = true` 表示 Plus。
- 提交记录从题页入口或已发现的本人提交详情 URL 读取，核对结果、时间、语言；查找标签先过滤目标 leetcode.cn 页面。不猜提交 ID 或接口，区分“曾经通过”和“最新结果”。
- 账号通过、仓库实现、本地测试分别取证，不能互相替代；公开题面不能证明账号状态。

## 题目档案

- 只创建当前指定题目，不提前创建后续题、不覆盖已有文件。按计划所属专题使用英文 snake_case 分类：Trie 为 `trie`，线段树为 `segment_tree`，不按多标签复制。
- 实现位于 `libs/<category>/problem_<题号>.py`，测试位于 `tests/<category>/test_<题号>.py`；分类目录含 `__init__.py`。`main.py` 仅为问候脚本。
- 在 OMP JavaScript Eval 调用 `scripts/read_leetcode_problem.mjs` 的 `readLeetCodeProblem(browser, titleSlug)`，用法见 `README.md`。脚本通过 Relay 读取官方中文题面、中文解题提示、Python3 模板及 Plus 属性，并关闭自有标签；不查询账号记录。
- 模块文档字符串收录题号、标题、完整官方中文描述、输入输出要求、约束、全部示例与解释、链接，以及按官方顺序排列的全部中文解题提示；解题提示与约束“提示”分开。不得使用英文、自行翻译、题解或补充解释；中文源缺失如实报告，无提示不编造。
- 先核对题面契约，再编写 PBT。复制官方 Python 初始模板，仅补标准库导入或等价内置类型注解；练习空方法用 `pass`，不写解法，参考模型只放测试。
- 空实现导致检查失败时如实报告，不跳过、标预期失败或用替身掩盖，不宣称实现已验证或 TDD Red 已完成。

## 代码与工具

- 生产代码仅用内置功能和标准库，可直接提交 LeetCode；第三方依赖仅用于测试、开发工具。
- 保留题目类名、方法名和签名；其他类名用 PascalCase，字段和内部方法用 snake_case。使用类型注解，实例可变状态在 `__init__` 初始化，不用共享类属性或可变默认参数。
- 遵循输入、返回和失败契约，不增加题外校验。只改授权范围；测试任务不改生产实现或无关输出。
- 开发 Python 固定 **3.15**，最低兼容 **>=3.10**，未经授权不提高最低版本。用 **uv** 管理环境、依赖，优先 `uv run`，不依赖仓库未定义的 helper。
- 配置在 `pyproject.toml`，pytest 使用 `pythonpath = ["."]`；`uv.lock` 锁定依赖，`.python-version` 选择解释器，`.envrc` 为被 Git 忽略的 direnv 入口。`.venv/` 和缓存不纳入源码修改。
- 测试、检查工具用 `uv add --dev`，同步更新 `pyproject.toml` 与 `uv.lock`；不引入额外构建流程。
- Python 语言服务可用时，用其查定义、引用、类型和重命名；改符号前查引用，改后查受影响文件诊断，不可用如实说明。编辑期诊断不替代以下检查；Pylance 配置及同名包区别见 `README.md`。

在仓库根目录设置当前专题 `C` 和题号 `N`：

```bash
C=trie
N=720
uv sync
uv run python -m pytest -q "tests/${C}/test_${N}.py"
uv run ruff check "libs/${C}/problem_${N}.py" "tests/${C}/test_${N}.py"
uv run mypy "libs/${C}/problem_${N}.py" "tests/${C}/test_${N}.py"
uv run python -m "libs.${C}.problem_${N}" # 仅在模块有可运行示例时
```

## 测试与验证

- 新增或修改测试使用 Hypothesis PBT，以独立参考模型验证用户可观察行为，不测源码或内部结构；每个样例使用独立状态。
- 策略显式覆盖题目完整合法范围，不缩小数量、长度等上下限；关联约束用预算分配保证，不生成超限字段再过滤。
- 随机样例兼顾成功、失配、共享前缀、候选竞争；每项约束的上下界及关键关联边界用 `@example` 固定覆盖，不另写普通参数化测试。
- 默认 `max_examples=100`、`derandomize=True`。保留正确断言和回归边界，不改参考模型迎合实现；只修授权范围内根因。
- 实现改动遵循 Red → Green → Refactor，各阶段运行该题完整相关测试集；回归覆盖复现场景及触发边界，静态检查不能替代测试。
- 交付列出实际检查及结果，不声称未运行的检查通过。
