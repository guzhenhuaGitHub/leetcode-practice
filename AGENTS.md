# Repository Guidelines

Python 力扣中国站（leetcode.cn）练习仓库。解题代码保持直接、可读，不引入不必要的框架。

写入或修改 Markdown 文件时，表述应言简意赅，避免重复和赘述，保留必要信息与约束。

## 练习计划

- `categories.md` 维护专题分类及完成状态；`plan.md` 只维护当前专题、按序目录和查询指导；题目顺序、完成状态和 Plus 标记分别维护在 `plans/<category>.md`，不重复题单。
- “继续下一题”从 `plan.md` 当前链接打开对应计划，按顺序选择首道未完成、非 Plus 题，不重新查询账号。“完成状态待核对”不阻断创建档案，也不代表账号未通过；Plus 属性缺失时报告资料缺失，不猜测。
- Plus 题用 🔒 标记，默认跳过且不勾选；仅用户明确要求时练习。
- 新专题从 `categories.md` 选择，写入 `plans/<category>.md`，文件名与实现分类目录一致；专题用二级标题，阶段用有序列表，题目用嵌套 checkbox，不用三级标题。核对完成后在 `plan.md` 目录登记链接；目录顺序决定专题接续顺序。
- 定制新专题时只纳入本人账号尚未 AC 的题，排除 `status = "ac"`；默认同时排除 Plus 题。此规则不追溯删除旧专题题目。
- 用户确认完成、账号提交通过或相关测试通过后，更新对应专题文件的 checkbox 和下一题提示；空模板不算完成。当前专题全部非 Plus 题完成后，更新 `plan.md` 当前指向；专题完成状态同步到 `categories.md`。历史专题重交不改当前指向或其他专题文件。

### 账号查询

- 仅制定专题计划或用户明确要求查看答题状态、提交记录、同步进度时查询；选题和创建档案不触发查询。
- 制定计划须批量核对全部候选题的账号状态和 Plus 属性，取得完整结果后再写计划；仅纳入已确认未 AC、非 Plus 的题，标 `[ ]`。候选已 AC 则排除并补选；未登录、请求失败或字段缺失时，不推断、不发布猜测计划。
- 先读 `skill://omp-browser-relay`，使用本人已登录 Chrome 打开自有标签：`browser.open({ name, url: "https://leetcode.cn/problemset/", app: "relay" })`。范围限用户指定题目或当前／新建专题。
- 在站内用 `tab.evaluate` 同源只读 `POST /graphql/`，设置 `credentials: "same-origin"`，JSON 请求体为 `{ query }`。先确认 `userStatus.isSignedIn = true`，再按题目链接的 `titleSlug` 查询 `questionFrontendId`、`status`、`isPaidOnly`；多题用别名批量查询。`isPaidOnly = true` 表示 Plus。
- 提交记录从题页入口或已发现的本人提交详情 URL 读取，核对结果、时间、语言；查找标签先过滤目标 leetcode.cn 页面。不猜提交 ID 或接口，区分“曾经通过”和“最新结果”。
- 账号通过、仓库实现、本地测试分别取证，不能互相替代；公开题面不能证明账号状态。

### 提交判题

- 执行入口为 `scripts/submit_leetcode_problem.mjs` 的 `submitLeetCodeProblem(browser, slug, sourcePath)`，在 OMP JavaScript Eval 中调用，用法见 `README.md`。优先复用脚本，不另写手动提交逻辑。
- 仅用户明确授权提交判题时执行；“保存草稿”不等于提交。可通过本人已登录 Chrome 的 Relay 同源调用站内接口，不依赖代码编辑器加载；先读 `skill://omp-browser-relay`，不导出 Cookie、Token 或 CSRF 凭据。
- 提交前确认 `userStatus.isSignedIn = true`；按目标 `titleSlug` 查询并核对 `questionFrontendId`、`questionId` 和 `codeSnippets.langSlug`。Python3 使用 `python3`；请求中的 `question_id` 使用内部 `questionId`，不是题号，不硬编码其他题的 ID。
- 从当前仓库文件提取提交代码：去掉文件头的模块文档字符串（题面、示例、约束、链接等），去掉整个顶层 `if __name__ == "__main__":` 块及其内部本地示例；单引号写法同样处理。保留官方模板注释、其他必要导入、辅助类和题目类，不改解法、不覆盖源文件。按 Python AST 识别待剥离的顶层节点并定位源码行范围，不用字符串切分截取。
- 平台类型的提交切换以 `scripts/submit_leetcode_problem.mjs` 的登记表为唯一来源，按模块路径与类型名精确匹配，只剥离已登记的顶层独立导入，不提交对应本地支持模块。混合导入、改名别名、条件导入不猜测处理；不误删普通算法辅助类或其他必要导入。官方类型定义注释和文档字符串保留。
- 新增平台类型支持时，先补充登记与回归，再提交；分别验证本地接口行为和提取代码使用平台注入类型的行为，不能互相替代。
- 接口及请求格式先从当前题页加载的官方脚本核对，不猜地址。已验证的提交接口为 `POST /problems/{titleSlug}/submit/`，JSON 请求体为 `{ lang: "python3", question_id: questionId, typed_code: code }`；设置 `credentials: "same-origin"`、`Content-Type: application/json`，在页面内复用当前 CSRF 凭据设置 `X-CSRFToken`，不输出凭据。
- 一次授权只发送一次提交请求，保存返回的 `submission_id`。超时、断连或响应不明时，不自动重投；先核对是否已有该次提交，无法确认时如实报告，避免重复记录。
- 使用返回的 ID 同源查询 `GET /submissions/detail/{submission_id}/v2/check/`。未完成时仅有界等待该次判题，超时报告待判；不猜提交 ID、不重复提交。
- HTTP 200 或取得提交 ID 只代表请求成功，不代表 AC。核对 `finished`、`state`、`status_msg` 和通过／总用例数；仅最终结果为 `Accepted` 时报告通过并按练习计划规则更新进度。报告提交详情链接、语言及实际判题结果，耗时和内存以接口返回为准；不把账号判题结果当成本地检查结果。
- 提交成功且取得本次最终 AC 后，后续流程不得因本地检查、Git 提交、标签清理等任何问题停止；修复授权范围内可处理的问题并复查，无法完成的步骤记录实际结果和阻碍，继续其余步骤及下一题／专题流程。不重新提交判题，不跳过检查、不提交检查未通过的代码、不虚报完成；需要用户选择专题时按练习计划规则发问。只有提交未成功或未取得本次最终 AC（包括非 AC、待判、超时未取得最终结果）时停止提交后的流程。

## 解题交流

- 用户寻求解法时，禁止提供代码；只讲解题思路、关键性质、步骤、边界与复杂度。

## 题目档案

- 只创建当前指定题目，不提前创建后续题、不覆盖已有文件。按计划所属专题使用英文 snake_case 分类：Trie 为 `trie`，线段树为 `segment_tree`，不按多标签复制。
- 实现位于 `libs/<category>/problem_<题号>.py`，测试位于 `tests/<category>/test_<题号>.py`；分类目录含 `__init__.py`。`main.py` 仅为问候脚本。
- 根据官方题面与模板确认平台提供的数据类型及其构造参数、字段、默认值和行为，不仅凭类名判断或复用同名类型。在对应专题下提供同接口本地支持模块，题目文件独立导入，不重复定义实际类型；支持模块不包含题目解法，官方类型定义注释和文档字符串原样保留。
- 本地支持的可变状态在实例中初始化，验证默认可变值隔离；提交登记与平台注入回归遵循“提交判题”规则。
- 在 OMP JavaScript Eval 调用 `scripts/read_leetcode_problem.mjs` 的 `readLeetCodeProblem(browser, titleSlug)`，用法见 `README.md`。脚本通过 Relay 读取官方中文题面、中文解题提示、Python3 模板及 Plus 属性，并关闭自有标签；不查询账号记录。
- 模块文档字符串收录题号、标题、完整官方中文描述、输入输出要求、约束、全部示例与解释、链接，以及按官方顺序排列的全部中文解题提示；解题提示与约束“提示”分开。不得使用英文、自行翻译、题解或补充解释；中文源缺失如实报告，无提示不编造。
- 先核对题面契约，再编写 PBT。原样保留官方 Python 初始模板，包括注释、节点定义注释和方法文档字符串，不删除或改写；仅在模板之外补充必要的标准库或本地支持导入，缺失的类型注解可补充等价内置类型注解。练习空方法用 `pass`，不写解法，参考模型只放测试。
- 创建 `problem_<题号>.py` 时，同时添加 `if __name__ == "__main__":` 块：收录题面全部官方示例，用 `for` 循环逐例调用并 `print` 返回值，方便直接运行文件；每个示例 case 旁添加预期结果的行尾注释，只写结果，不加其他文字；每例使用独立实例与输入，设计类题按示例执行完整操作序列并打印返回值列表。不写解法，不以打印结果代替测试断言。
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
- 二叉树测试用例与题面示例保持一致：树用层序数组表示，`None` 表示空节点，其余参数按题目给出（如 `(数组, 目标和)`）；固定示例和随机用例均使用此格式，在调用解法前构建 `TreeNode`，不以父节点下标等内部记录作为用例输入。
- 策略显式覆盖题目完整合法范围，不缩小数量、长度等上下限；关联约束用预算分配保证，不生成超限字段再过滤。
- 随机样例兼顾成功、失配、共享前缀、候选竞争；每项约束的上下界及关键关联边界用 `@example` 固定覆盖，不另写普通参数化测试。
- 默认 `max_examples=100`、`derandomize=True`。保留正确断言和回归边界，不改参考模型迎合实现；只修授权范围内根因。
- 实现改动遵循 Red → Green → Refactor，各阶段运行该题完整相关测试集；回归覆盖复现场景及触发边界，静态检查不能替代测试。
- 交付列出实际检查及结果，不声称未运行的检查通过。
