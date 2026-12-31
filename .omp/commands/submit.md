---
description: 提交力扣题目；WA 补回归，AC 后提交 Git 并衔接下一题或专题
argument-hint: "[题号]"
---

参数：$ARGUMENTS。

项目规则见 `AGENTS.md`，接口用法见 `scripts/README.md`。本命令只编排流程：

1. **编排**：一次 Eval 调用 `runSubmitWorkflow(browser, 参数)`，保留完整结果，仅打印 `summarizeSubmitWorkflow`。脚本定位并提交一次；最终 AC 后并行检查当前题与准备下一题资料，返回变化文本及检查详情路径。
2. **错误用例回归**：Wrong Answer 时，按项目规则将本次失败 case 补入实现测试并验证，然后停止；其他非最终 AC 结果直接停止。
3. **进度与提交**：仅应用返回的变化；失败时读取 `detailsPath` 修复，用 `checkPracticeProblem(target)` 复查并仅打印摘要。检查通过后，用 Eval `commit` 仅提交已完成题及相关进度：归属明确且无 `Review` 时，同一 Eval 完成 `draft → 必要的 take/only → commit`；否则先 `show` 核对，不盲选额外改动。不 push。AC 后单项失败不阻断其他步骤。
4. **衔接**：有下一题时，`problem.existing` 表示档案齐全；否则直接复用保留的 `workflow.problem`，不重复查询，批量完整创建缺失的题目模板、示例入口与 PBT，不写中间占位文件、不覆盖已有文件。全部写完后用 `checkPracticeProblem(next)` 验证一次；已有档案也验证，失败详情按需读取并仅在修复后复查。无后续题时推荐专题供用户选择，再批量核对候选。新计划与下一题档案不纳入上一步提交。

报告判题结果及链接、提交哈希、下一专题／题目及文件路径、检查结果和阻碍。
