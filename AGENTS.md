# Repository Guidelines

## Project Overview

Python LeetCode 练习仓库。保持解题代码直接、可读，不引入未需要的服务层或框架。

### Trie Practice Plan

题单来自此前讨论；以下为按知识点整理的建议练习顺序，不代表已完成。当前正在练习 211。

1. **基础结构**：208 实现 Trie（前缀树）→ 211 添加与搜索单词 - 数据结构设计 → 1804 实现 Trie II（前缀树）。掌握插入、精确/前缀查询、终止标记、通配搜索及计数删除。
2. **前缀应用**：648 单词替换 → 677 键值映射 → 720 词典中最长的单词 → 2416 字符串的前缀分数和。练习最短词根、前缀聚合与路径条件。
3. **组合查询与编码**：1268 搜索推荐系统 → 745 前缀和后缀搜索 → 820 单词的压缩编码。练习候选排序、前后缀索引及反向 Trie；对比排序数组等替代方案，不强制每题使用 Trie。
4. **进阶搜索与结构**：212 单词搜索 II → 1032 字符流 → 1948 删除系统中的重复文件夹。练习 Trie 与回溯、流式后缀查询、子树结构判重的结合。

## New Problem Files

- 仅为用户指定的题目创建 `libs/problem_<题号>.py` 和 `tests/test_<题号>.py`，不提前创建后续题目，也不覆盖已有文件。
- 先核对题目描述、输入约束、返回规则和提交接口，再按下文测试约定编写 PBT。
- 新建题目时，将题目提供的 Python 初始模板复制到生产文件，保留类名、方法名和签名；仅补充本地运行所需的标准库导入，或使用等价的内置类型注解。空方法体使用 `pass` 保证语法有效，不写解题逻辑或参考解法；参考模型仅放在测试文件。
- 测试使用题目要求的类名和方法签名。实现缺失时允许测试失败，不用跳过、预期失败标记或替身掩盖缺失；运行该题测试并报告实际原因，不宣称实现已验证或 TDD Red 阶段已完成。
- `main.py` 只是问候脚本，不是题目实现的统一入口。

## Key Directories

- `libs/`：可导入的题目实现。
- `tests/`：对应题目的测试。
- `.venv/`：uv 管理的本地环境；缓存与依赖目录不纳入源码修改。

## Development Commands

在仓库根目录执行；先将 `N` 设为当前题号。题目模块提供可运行示例时才运行最后一条命令。

```bash
N=720
uv sync                                     # 安装锁定依赖，默认包含 dev 组
uv run python -m pytest -q "tests/test_${N}.py" # 当前题完整相关测试集
uv run ruff check libs tests main.py         # lint
uv run mypy libs tests main.py               # 类型检查
uv run python -m "libs.problem_${N}"         # 题目示例（如有）
```

测试和检查工具使用 `uv add --dev`。修改开发依赖时同步更新 `pyproject.toml` 与 `uv.lock`。没有单独的构建流程，不额外引入。

## Code Conventions & Common Patterns

- 生产代码只使用 Python 内置功能和标准库，必须可直接提交到 LeetCode；第三方依赖仅用于测试和开发工具。
- 类名用 PascalCase，字段和内部方法用 snake_case；保留题目要求的 API 名称。
- 使用类型注解；在 `__init__` 中初始化实例的可变状态，避免共享类属性或可变默认参数。
- 输入、返回值和失败行为遵循题目契约，不擅自增加题目约束之外的校验。
- Ruff 和 mypy 的具体规则以 `pyproject.toml` 为准。
- 只修改授权范围；测试任务不修改生产实现，也不顺手更改无关输出。

## Important Files

- `pyproject.toml`：依赖、Ruff、mypy 与 pytest 配置；pytest 的 `pythonpath = ["."]` 支持根目录模块导入。
- `uv.lock`：可重复安装的依赖版本。
- `.python-version`：开发解释器选择。
- `.envrc`：本地 direnv 环境入口，使用 `layout uv`；被 Git 忽略。

## Runtime/Tooling Preferences

开发解释器固定为 Python **3.15**，项目最低兼容声明为 **>=3.10**，两者职责不同。不要无授权提高最低版本。Ruff 从项目兼容声明推导目标，mypy 默认使用运行它的解释器版本。

使用 **uv** 管理依赖和环境，运行命令优先 `uv run`。direnv 的 `layout uv` 激活同一个项目环境，不与 `layout python3` 混用。`load_dotenvs`、`watch_lang_files` 是未在仓库定义的本地 helper，不假设其他机器具备它们。

## Testing & QA

- 编写或修改测试必须采用 Hypothesis PBT，用独立参考模型验证用户可观察行为，不测试源码文本或内部结构。每个样例使用独立状态。
- 生成输入遵守当前题目约束；随机规模可缩小以保持测试快速，但应生成有意义的成功、失败和竞争候选场景，避免样例几乎全落在同一结果。
- 默认配置 `max_examples=100`、`derandomize=True`。
- 题目示例、固定回归和关键边界放在 PBT 的 `@example` 中，不另写普通参数化测试；按题目选择边界，不生成题目禁止的输入。
- 保留正确断言和回归边界；失败时修复授权范围内的根因，不改变参考模型来迎合实现。
- 实现性修改遵循 Red → Green → Refactor；各阶段运行该题完整相关测试集。回归测试需覆盖复现场景和触发边界；不能用静态检查代替实际测试。
- 没有配置覆盖率阈值或 CI 门禁。交付时说明实际运行的检查与结果；未运行的检查不能声称通过。
