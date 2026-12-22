---
description: 提交力扣题目；仅 AC 后提交 Git 并衔接下一题或专题
argument-hint: "[题号]"
---

参数：$ARGUMENTS。仅接受一个正整数题号；无参数则提交 `plan.md` 当前专题首道未完成、非 Plus 题。参数无效、目标不唯一或无可提交题时停止，不回退选题；无参数且当前专题已完成则跳至第 3 步。

遵循 `AGENTS.md`，脚本用法见 `README.md`。**本次最终 AC 后，任何后续问题都不得中断其余流程；记录阻碍并继续，不重投、不虚报完成。**

1. 用 `scripts/practice_plan.mjs` 的 `resolvePracticeTarget` 定位，再用现有脚本提交一次；未成功或未取得最终 AC 时停止。
2. 检查、修复、复查；用 `advancePracticePlan` 生成进度更新。检查通过后，用 Eval `commit` 仅提交该题实现、测试及完成状态，不 push。
3. 用 `getNextPracticeTarget` 衔接并准备下一题；无后续已规划题时推荐专题供用户选择，定制时用 `scripts/read_leetcode_account_status.mjs` 批量核对候选。新计划与下一题档案不纳入上一步提交。

报告判题结果及链接、提交哈希、下一专题／题目及文件路径、检查结果和阻碍。
