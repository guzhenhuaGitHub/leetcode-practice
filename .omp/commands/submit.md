---
description: 提交力扣题目；仅 AC 后提交 Git 并衔接下一题或专题
argument-hint: "[题号]"
---

参数：$ARGUMENTS。

项目规则见 `AGENTS.md`，接口用法见 `scripts/README.md`。本命令只编排流程：

1. **定位与判题**：用 `getPracticePlanPaths` 和 `resolvePracticeTarget` 定位，有目标时按项目提交规则判题。无参数且当前专题已完成时，转第 3 步。
2. **检查与提交**：用 `scripts/check_problem.py` 检查、修复、复查；用 `advancePracticePlan` 生成进度更新，仅应用变化。检查通过后，用 Eval `commit` 仅提交已完成题及相关进度，不 push。
3. **衔接下一题**：用 `getNextPracticeTarget` 准备下一题。无后续已规划题时，推荐专题供用户选择，再批量核对候选。新计划与下一题档案不纳入第 2 步提交。

报告判题结果及链接、提交哈希、下一专题／题目及文件路径、检查结果和阻碍。
