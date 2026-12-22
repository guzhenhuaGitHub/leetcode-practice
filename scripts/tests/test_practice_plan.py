import json
import subprocess
from typing import Any

from hypothesis import example, given, settings
from hypothesis import strategies as st

HARNESS = r"""
import { readFileSync } from 'node:fs';
import { resolvePracticeTarget, getNextPracticeTarget, advancePracticePlan } from './scripts/practice_plan.mjs';
const config = JSON.parse(readFileSync(0, 'utf8'));
try {
    const result = config.action === 'advance'
        ? advancePracticePlan(config.plan, config.categories, config.id, config.verdict)
        : config.action === 'next' ? getNextPracticeTarget(config.plan)
        : resolvePracticeTarget(config.plan, config.argument);
    console.log(JSON.stringify({result}));
} catch (error) {
    console.log(JSON.stringify({error: error.message}));
}
"""


def run_plan(**config: Any) -> dict[str, Any]:
    completed = subprocess.run(
        ["node", "--input-type=module", "-e", HARNESS], input=json.dumps(config),
        capture_output=True, text=True, check=True, timeout=10,
    )
    return json.loads(completed.stdout)


@settings(max_examples=100, derandomize=True)
@given(number=st.integers(1, 10**6), done=st.booleans(), locked=st.booleans(), explicit=st.integers(0, 2))
@example(number=841, done=True, locked=True, explicit=0)
@example(number=841, done=False, locked=True, explicit=2)
@example(number=841, done=True, locked=False, explicit=1)
def test_resolution_selects_only_the_requested_or_next_eligible_problem(
    number: int, done: bool, locked: bool, explicit: int,
) -> None:
    plan = (
        "## 二叉树\n\n本专题已完成。\n"
        f"- [x] [{number + 2}. 旧题](https://leetcode.cn/problems/old-problem/)\n"
        "## 图\n\n当前专题：图。\n"
        f"- [{'x' if done else ' '}] [{number}. 第一题](https://leetcode.cn/problems/first-problem/)\n"
        f"- [ ] {'🔒 ' if locked else ''}[{number + 1}. 第二题](https://leetcode.cn/problems/second-problem/)\n"
    )
    argument = "" if explicit == 0 else str(number + explicit - 1)
    output = run_plan(plan=plan, argument=argument)
    expected = number + explicit - 1 if explicit else number if not done else None if locked else number + 1
    if expected is None:
        assert output["result"] is None
    else:
        target = output["result"]
        assert target["id"] == str(expected)
        assert target["topic"] == "图"
        assert target["category"] == "graph"
        assert target["sourcePath"] == f"libs/graph/problem_{expected}.py"
        assert target["testPath"] == f"tests/graph/test_{expected}.py"
        assert target["slug"] == ("first-problem" if expected == number else "second-problem")


@settings(max_examples=100, derandomize=True)
@given(scenario=st.sampled_from(["zero", "negative", "multiple", "unknown", "duplicate", "empty", "ambiguous"]))
@example(scenario="duplicate")
@example(scenario="ambiguous")
def test_invalid_selection_never_falls_back(scenario: str) -> None:
    plan = "## 图\n\n当前专题：图。\n- [ ] [841. 房间](https://leetcode.cn/problems/keys-and-rooms/)\n"
    argument = {"zero": "0", "negative": "-1", "multiple": "841 124", "unknown": "124"}.get(scenario, "841")
    if scenario == "duplicate":
        plan += "## 二叉树\n- [ ] [841. 重复](https://leetcode.cn/problems/keys-and-rooms/)\n"
    elif scenario == "empty":
        plan = "## 图\n"
        argument = ""
    elif scenario == "ambiguous":
        plan += "## 二叉树\n当前专题：二叉树。\n- [ ] [124. 路径](https://leetcode.cn/problems/binary-tree-maximum-path-sum/)\n"
        argument = ""
    assert "error" in run_plan(plan=plan, argument=argument)


@settings(max_examples=100, derandomize=True)
@given(last=st.booleans(), verdict=st.sampled_from([
    "accepted", "wrong", "unfinished", "timeout", "bad-state", "missing-finished", "missing-timeout",
]))
@example(last=True, verdict="accepted")
@example(last=False, verdict="accepted")
@example(last=True, verdict="timeout")
@example(last=True, verdict="bad-state")
@example(last=True, verdict="missing-finished")
@example(last=True, verdict="missing-timeout")
def test_advance_requires_final_acceptance_and_preserves_other_progress(last: bool, verdict: str) -> None:
    plan = (
        "# 计划\n\n## 图\n\n当前专题：图。下一题：841. 房间，非 Plus。\n"
        "1. 遍历\n   - [ ] [841. 房间](https://leetcode.cn/problems/keys-and-rooms/)\n"
        f"   - [{'x' if last else ' '}] [133. 克隆](https://leetcode.cn/problems/clone-graph/)\n"
        "   - [ ] 🔒 [999. 付费](https://leetcode.cn/problems/paid-problem/)\n"
        "## 二叉树\n\n待练习。\n- [ ] [124. 路径和](https://leetcode.cn/problems/binary-tree-maximum-path-sum/)\n"
    )
    categories = "# 专题分类\n- [ ] 图（209）\n- [ ] 二叉树（229）\n"
    result = {"finished": verdict != "unfinished", "state": "SUCCESS", "status_msg": "Accepted" if verdict != "wrong" else "Wrong Answer", "timedOut": verdict == "timeout"}
    if verdict == "bad-state":
        result["state"] = "FAILURE"
    elif verdict == "missing-finished":
        result.pop("finished")
    elif verdict == "missing-timeout":
        result.pop("timedOut")
    output = run_plan(action="advance", plan=plan, categories=categories, id="841", verdict=result)
    if verdict != "accepted":
        assert "error" in output
        return
    progress = output["result"]
    assert "- [x] [841." in progress["planText"]
    assert "- [ ] 🔒 [999." in progress["planText"]
    assert "- [ ] [124." in progress["planText"]
    assert progress["topicCompleted"] is last
    assert progress["next"]["id"] == ("124" if last else "133")
    assert ("- [x] 图（209）" in progress["categoriesText"]) is last
    assert "- [ ] 二叉树（229）" in progress["categoriesText"]
    assert run_plan(action="next", plan=progress["planText"])["result"]["id"] == progress["next"]["id"]
    repeated = run_plan(action="advance", plan=progress["planText"], categories=progress["categoriesText"], id="841", verdict=result)["result"]
    assert repeated == progress


@settings(max_examples=100, derandomize=True)
@given(scenario=st.sampled_from([
    "no-next", "planned-next", "missing-category", "unknown-topic", "duplicate-default", "historical",
]))
@example(scenario="no-next")
@example(scenario="planned-next")
@example(scenario="missing-category")
@example(scenario="unknown-topic")
@example(scenario="duplicate-default")
@example(scenario="historical")
def test_topic_completion_and_historical_submission_boundaries(scenario: str) -> None:
    plan = (
        "## 二叉树\n当前专题：二叉树。\n"
        "- [ ] [124. 路径和](https://leetcode.cn/problems/binary-tree-maximum-path-sum/)\n"
        "- [ ] 🔒 [999. 付费](https://leetcode.cn/problems/paid-problem/)\n"
    )
    categories = "- [ ] 二叉树（229）\n- [ ] 图（209）\n"
    if scenario == "duplicate-default":
        plan += "## 图\n- [ ] [124. 重复](https://leetcode.cn/problems/duplicate/)\n"
        assert "error" in run_plan(plan=plan, argument="")
        return
    if scenario == "unknown-topic":
        assert "error" in run_plan(plan=plan.replace("二叉树", "自定义"), argument="124")
        return
    if scenario in ("planned-next", "historical"):
        plan += "## 图\n待练习。\n- [ ] [841. 房间](https://leetcode.cn/problems/keys-and-rooms/)\n"
    if scenario == "historical":
        plan = plan.replace("当前专题：二叉树。", "本专题已完成。").replace("- [ ] [124.", "- [x] [124.")
        plan = plan.replace("待练习。", "当前专题：图。")
    verdict = {"finished": True, "state": "SUCCESS", "status_msg": "Accepted", "timedOut": False}
    output = run_plan(action="advance", plan=plan, categories="" if scenario == "missing-category" else categories, id="124", verdict=verdict)
    if scenario == "missing-category":
        assert "error" in output
        return
    progress = output["result"]
    assert progress["topicCompleted"]
    assert "- [x] 二叉树（229）" in progress["categoriesText"]
    assert "- [ ] 图（209）" in progress["categoriesText"]
    if scenario == "no-next":
        assert progress["next"] is None
        assert run_plan(plan=progress["planText"], argument="")["result"] is None
        assert run_plan(action="next", plan=progress["planText"])["result"] is None
    else:
        assert progress["next"]["id"] == "841"
        assert run_plan(plan=progress["planText"], argument="")["result"]["id"] == "841"


TOPIC_FIXTURE = [
    ("Trie（字典树）", 208, "implement-trie-prefix-tree"),
    ("线段树", 307, "range-sum-query-mutable"),
    ("单调栈", 739, "daily-temperatures"),
    ("滑动窗口", 239, "sliding-window-maximum"),
    ("二分查找", 704, "binary-search"),
    ("堆（优先队列）", 502, "ipo"),
    ("贪心", 630, "course-schedule-iii"),
    ("动态规划", 97, "interleaving-string"),
    ("回溯", 1239, "maximum-length-of-a-concatenated-string-with-unique-characters"),
    ("二叉树", 124, "binary-tree-maximum-path-sum"),
    ("图", 841, "keys-and-rooms"),
]


@settings(max_examples=100, derandomize=True)
@given(scenario=st.sampled_from(["208", "502", "1804", "future-partial", "future-complete"]))
@example(scenario="208")
@example(scenario="502")
@example(scenario="1804")
@example(scenario="future-partial")
@example(scenario="future-complete")
def test_noncurrent_submission_preserves_historical_and_current_navigation(scenario: str) -> None:
    current_index = 8 if scenario.startswith("future") else 10
    sections = []
    category_rows = []
    completed_names = []
    for index, (topic, number, slug) in enumerate(TOPIC_FIXTURE):
        if index < current_index:
            status = f"本专题已完成（2026-12-18）。下一专题：{TOPIC_FIXTURE[index + 1][0]}。"
        elif index == current_index:
            status = f"当前专题：{topic}。下一题：{number}. 题目{number}，非 Plus。保留备注。"
        else:
            status = "待练习。"
        section = (
            f"## {topic}\n{status}\n"
            f"- [{'x' if index < current_index else ' '}] [{number}. 题目{number}](https://leetcode.cn/problems/{slug}/)\n"
        )
        if index == 0:
            section += "- [ ] 🔒 [1804. 字典树 II](https://leetcode.cn/problems/implement-trie-ii-prefix-tree/)\n"
        if index == 10 and scenario == "future-partial":
            section += "- [ ] [133. 克隆图](https://leetcode.cn/problems/clone-graph/)\n"
        sections.append(section)
        category = "字典树" if index == 0 else topic
        display = "堆" if index == 5 else category
        row = f"- [{'x' if index < current_index else ' '}] {category}（100）"
        if index < current_index:
            row += f"—— 已完成 [{display}专题计划](plan.md#topic-{index})"
            completed_names.append(display)
        category_rows.append(row)
    plan = "\n".join(sections)
    categories = f"当前{'、'.join(completed_names)}专题已完成，其余暂未勾选。\n" + "\n".join(category_rows)
    selected_id = "841" if scenario.startswith("future") else scenario
    verdict = {"finished": True, "state": "SUCCESS", "status_msg": "Accepted", "timedOut": False}
    progress = run_plan(action="advance", plan=plan, categories=categories, id=selected_id, verdict=verdict)["result"]
    expected = plan.replace(f"- [ ] [{selected_id}.", f"- [x] [{selected_id}.").replace(
        f"- [ ] 🔒 [{selected_id}.", f"- [x] 🔒 [{selected_id}.",
    )
    if scenario == "future-complete":
        expected = expected.replace("## 图\n待练习。", "## 图\n本专题全部非 Plus 题已完成。")
        assert "- [x] 图（100）" in progress["categoriesText"]
    else:
        assert progress["categoriesText"] == categories
    assert progress["planText"] == expected
    assert progress["next"]["id"] == str(TOPIC_FIXTURE[current_index][1])
    assert progress["topicCompleted"] is (scenario != "future-partial")
    repeated = run_plan(action="advance", plan=progress["planText"], categories=progress["categoriesText"], id=selected_id, verdict=verdict)["result"]
    assert repeated == progress


@settings(max_examples=100, derandomize=True)
@given(in_summary=st.booleans(), linked=st.booleans(), done=st.booleans())
@example(in_summary=True, linked=True, done=True)
@example(in_summary=False, linked=False, done=False)
def test_heap_completion_keeps_the_canonical_summary_and_link_label(
    in_summary: bool, linked: bool, done: bool,
) -> None:
    plan = (
        "## 字典树\n本专题已完成。\n"
        "## 二分查找\n本专题已完成。\n- [x] [704. 查找](https://leetcode.cn/problems/binary-search/)\n"
        "## 堆（优先队列）\n当前专题：堆（优先队列）。\n"
        f"- [{'x' if done else ' '}] [502. IPO](https://leetcode.cn/problems/ipo/)\n"
        "## 图\n待练习。\n- [ ] [841. 房间](https://leetcode.cn/problems/keys-and-rooms/)\n"
    )
    summary = "当前字典树、二分查找" + ("、堆" if in_summary else "") + "专题已完成，其余暂未勾选。"
    categories = summary + "\n- [x] 字典树（72）\n- [x] 二分查找（380）\n- [ ] 堆（优先队列）（241）"
    if linked:
        categories += "—— 已完成 [堆专题计划](plan.md#堆优先队列)"
    categories += "\n- [ ] 图（209）\n"
    verdict = {"finished": True, "state": "SUCCESS", "status_msg": "Accepted", "timedOut": False}
    progress = run_plan(action="advance", plan=plan, categories=categories, id="502", verdict=verdict)["result"]
    output_summary = progress["categoriesText"].splitlines()[0]
    assert output_summary.count("堆") == 1
    assert "堆（优先队列）" not in output_summary
    assert "[堆专题计划](plan.md#堆优先队列)" in progress["categoriesText"]
    assert "[堆（优先队列）专题计划]" not in progress["categoriesText"]
