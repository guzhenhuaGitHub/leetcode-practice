# Repository Guidelines

## Project Overview

Python LeetCode 练习仓库。目前核心题目是 211：用 Trie 实现单词添加和包含 `.` 的搜索。保持解题代码直接、可读，不引入未需要的服务层或框架。

## Architecture & Data Flow

- `libs/problem_211.py`：`TrieNode`、`WordDictionary` 均继承 Pydantic `BaseModel`。状态保存在内存中的可变节点树。
- 添加：从根节点逐字符创建或复用 `children`，最后设置 `is_word`。
- 搜索：`search` 委托 `match`；普通字符沿子节点前进，`.` 尝试各子节点。点必须消费一个字符；输入耗尽后检查单词终止标记，不能以叶节点判定单词结束。
- `tests/test_211.py` 用单词集合及独立字符匹配逻辑作参考模型，不依赖 Trie 内部结构。
- `main.py` 只是问候脚本，不是题目实现的统一入口。当前实现是同步代码，无外部存储或依赖注入层。

## Key Directories

- `libs/`：可导入的题目实现，采用 `problem_211.py` 这类合法模块名。
- `tests/`：对应题目的测试，采用 `test_211.py` 命名。
- `.venv/`：uv 管理的本地环境；缓存与依赖目录不纳入源码修改。

## Development Commands

在仓库根目录执行：

```bash
uv sync                                      # 安装锁定依赖，默认包含 dev 组
uv run python -m pytest -q tests/test_211.py   # 211 完整相关测试集
uv run ruff check libs tests main.py          # lint
uv run mypy libs tests main.py                # 类型检查
uv run python -m libs.problem_211             # 题目示例
uv run python main.py                        # 根目录问候脚本
```

添加依赖使用 `uv add`；测试和检查工具使用 `uv add --dev`。同步提交 `pyproject.toml` 与 `uv.lock`。没有单独配置构建命令或构建后端，不额外引入构建流程。

## Code Conventions & Common Patterns

- 编写或修改代码必须符合 Pydantic v2 的模型、字段声明、验证及序列化规范，遵循现有 `BaseModel`、类型注解和默认值工厂模式。
- 类名用 PascalCase，字段和内部方法用 snake_case；保留题目要求的 API 名称，如 `addWord`。
- 使用类型注解。递归字段写作 `dict[str, "TrieNode"]`；可变默认值及模型实例使用 `Field(default_factory=...)`。
- 缺失子节点返回 `False`；查询失败不是异常。不要擅自新增题目约束之外的输入契约。
- Ruff 启用 `E4/E7/E9/F/I/UP/B`，检查基础错误、导入顺序、现代语法和易错写法。mypy 启用 `pydantic.mypy`、构造参数类型及动态必填别名检查。
- `TrieNode` 使用 `@model_serializer`；当前输出键包含 `childre`。序列化名称属于现有输出，不在无关任务中顺手更名。
- 只修改授权范围；写测试时不要顺手修改生产实现，也不要放宽正确断言来消除失败。

## Important Files

- `pyproject.toml`：依赖、Ruff、mypy 与 pytest 配置；pytest 的 `pythonpath = ["."]` 支持根目录模块导入。
- `uv.lock`：可重复安装的依赖版本。
- `.python-version`：开发解释器选择。
- `.envrc`：本地 direnv 环境入口，使用 `layout uv`；被 Git 忽略。
- `README.md`：目前为空；运行和检查流程见本文。

## Runtime/Tooling Preferences

开发解释器固定为 Python **3.15**，项目最低兼容声明为 **>=3.10**，两者职责不同。不要无授权提高最低版本。Ruff 从项目兼容声明推导目标，mypy 默认使用运行它的解释器版本。

使用 **uv** 管理依赖和环境，运行命令优先 `uv run`。direnv 的 `layout uv` 激活同一个项目环境，不与 `layout python3` 混用。`load_dotenvs`、`watch_lang_files` 是未在仓库定义的本地 helper，不假设其他机器具备它们。

## Testing & QA

- 编写或修改测试必须采用 Hypothesis PBT，通过生成策略和性质断言验证行为；固定回归与边界用例使用 PBT 内的 `@example`，不另写普通参数化测试。
- pytest + Hypothesis。PBT 生成长度 1–25 的小写单词、最多两个点的搜索模式，以及最多 40 个交错操作；配置最多 100 个生成样例并使用 `derandomize=True`。
- `@example` 固定覆盖空字典、共享前缀、重复添加、通配符及长度不匹配。保留这些回归边界；失败时修复授权范围内的根因，不改变参考模型来迎合实现。
- 测试行为与参考模型，不测试源码文本或内部实现。每个样例创建独立 `WordDictionary`，不共享可变状态。
- 实现性修改遵循 Red → Green → Refactor；各阶段运行该题完整相关测试集。回归测试需覆盖复现场景和触发边界；不能用静态检查代替实际测试。
- 没有配置覆盖率阈值或 CI 门禁。交付时说明实际运行的检查与结果；未运行的检查不能声称通过。
