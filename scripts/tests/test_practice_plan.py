import json
import subprocess
from typing import Any

from hypothesis import example, given, settings
from hypothesis import strategies as st

HARNESS = r"""
import { readFileSync } from 'node:fs';
import { getPracticePlanPaths, resolvePracticeTarget, getNextPracticeTarget, advancePracticePlan } from './scripts/practice_plan.mjs';
const config = JSON.parse(readFileSync(0, 'utf8'));
try {
    const result = config.action === 'advance'
        ? advancePracticePlan(config.index, config.plans, config.categories, config.id, config.verdict)
        : config.action === 'next' ? getNextPracticeTarget(config.index, config.plans)
        : resolvePracticeTarget(config.index, config.plans, config.argument);
    console.log(JSON.stringify({result, paths: getPracticePlanPaths(config.index)}));
} catch (error) {
    console.log(JSON.stringify({error: error.message}));
}
"""
ACCEPTED = {"finished": True, "state": "SUCCESS", "status_msg": "Accepted", "timedOut": False}


def run_plan(**config: Any) -> dict[str, Any]:
    completed = subprocess.run(
        ["node", "--input-type=module", "-e", HARNESS], input=json.dumps(config),
        capture_output=True, text=True, check=True, timeout=10,
    )
    return json.loads(completed.stdout)


def workspace(topics: list[tuple[str, str, str]], current: str | None) -> dict[str, Any]:
    plans = {f"plans/{category}.md": f"## {title}\n\n{text}\n" for category, title, text in topics}
    title = next((title for category, title, _ in topics if category == current), None)
    status = f"当前专题：[{title}](plans/{current}.md)。保留备注。" if current else "当前专题：无。"
    index = "# 解题计划\n\n" + status + "\n\n## 专题目录\n" + "\n".join(
        f"{number}. [{title}](plans/{category}.md)" for number, (category, title, _) in enumerate(topics, 1)
    ) + "\n"
    return {"index": index, "plans": plans}


def question(number: int, done: bool = False, locked: bool = False) -> str:
    return f"- [{'x' if done else ' '}] {'🔒 ' if locked else ''}[{number}. 题目{number}](https://leetcode.cn/problems/problem-{number}/)"


@settings(max_examples=100, derandomize=True)
@given(number=st.integers(1, 10**9), done=st.booleans(), locked=st.booleans(), explicit=st.integers(0, 2))
@example(number=841, done=True, locked=True, explicit=0)
@example(number=841, done=False, locked=True, explicit=2)
@example(number=841, done=True, locked=False, explicit=1)
def test_resolution_uses_index_order_and_explicit_global_uniqueness(
    number: int, done: bool, locked: bool, explicit: int,
) -> None:
    data = workspace([
        ("binary_tree", "二叉树", question(number + 2, True)),
        ("graph", "图", question(number, done) + "\n" + question(number + 1, locked=locked)),
    ], "graph")
    data["plans"]["plans/unlisted.md"] = "## 未登记\n" + question(number)
    argument = "" if explicit == 0 else str(number + explicit - 1)
    output = run_plan(**data, argument=argument)
    assert output["paths"] == ["plans/binary_tree.md", "plans/graph.md"]
    expected = number + explicit - 1 if explicit else number if not done else None if locked else number + 1
    if expected is None:
        assert output["result"] is None
    else:
        target = output["result"]
        assert target["id"] == str(expected)
        assert target["topic"] == "图"
        assert target["category"] == "graph"
        assert target["planPath"] == "plans/graph.md"
        assert target["sourcePath"] == f"libs/graph/problem_{expected}.py"
        assert target["testPath"] == f"tests/graph/test_{expected}.py"


@settings(max_examples=100, derandomize=True)
@given(scenario=st.sampled_from([
    "zero", "negative", "multiple", "unknown", "duplicate", "empty", "missing-file", "wrong-title",
    "bad-path", "absolute-path", "outside-path", "nested-path", "wrong-extension", "duplicate-directory",
    "duplicate-path", "duplicate-title", "missing-current", "unknown-current", "multiple-current", "multiple-title", "legacy",
]))
@example(scenario="missing-file")
@example(scenario="bad-path")
@example(scenario="duplicate")
@example(scenario="wrong-title")
@example(scenario="multiple-current")
@example(scenario="absolute-path")
@example(scenario="outside-path")
@example(scenario="nested-path")
@example(scenario="wrong-extension")
@example(scenario="duplicate-directory")
@example(scenario="legacy")
@example(scenario="multiple-title")
def test_invalid_workspace_or_argument_never_falls_back(scenario: str) -> None:
    data = workspace([("graph", "图", question(841)), ("binary_tree", "二叉树", question(124))], "graph")
    argument = {"zero": "0", "negative": "-1", "multiple": "841 124", "unknown": "999"}.get(scenario, "")
    if scenario == "duplicate":
        data["plans"]["plans/binary_tree.md"] = "## 二叉树\n" + question(841)
    elif scenario == "empty":
        data["plans"]["plans/graph.md"] = "## 图\n"
    elif scenario == "missing-file":
        del data["plans"]["plans/binary_tree.md"]
    elif scenario == "wrong-title":
        data["plans"]["plans/graph.md"] = "## 二叉树\n" + question(841)
    elif scenario in ("bad-path", "absolute-path", "outside-path", "nested-path", "wrong-extension"):
        path = {
            "bad-path": "plans/../graph.md", "absolute-path": "/plans/graph.md",
            "outside-path": "other/graph.md", "nested-path": "plans/sub/graph.md", "wrong-extension": "plans/graph.json",
        }[scenario]
        data["index"] = data["index"].replace("plans/graph.md", path)
    elif scenario == "duplicate-directory":
        data["index"] += "## 专题目录\n1. [图](plans/graph.md)\n"
    elif scenario == "multiple-title":
        data["plans"]["plans/graph.md"] += "## 二叉树\n" + question(124)
    elif scenario == "legacy":
        data["index"] = "## 图\n当前专题：图。\n" + question(841)
    elif scenario == "duplicate-path":
        data["index"] += "3. [重复](plans/graph.md)\n"
    elif scenario == "duplicate-title":
        data["index"] = data["index"].replace("2. [二叉树]", "2. [图]")
    elif scenario == "missing-current":
        data["index"] = data["index"].replace("当前专题：", "旧专题：")
    elif scenario == "unknown-current":
        data["index"] = data["index"].replace("当前专题：[图](plans/graph.md)", "当前专题：[未知](plans/unknown.md)")
    elif scenario == "multiple-current":
        data["index"] += "当前专题：[二叉树](plans/binary_tree.md)。\n"
    assert "error" in run_plan(**data, argument=argument)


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
def test_advance_updates_only_target_current_and_completion_documents(last: bool, verdict: str) -> None:
    data = workspace([
        ("trie", "Trie（字典树）", "保留专题说明。\n" + question(208, True)),
        ("graph", "图", "保留专题说明。\n" + question(841) + "\n" + question(133, last) + "\n" + question(999, locked=True)),
        ("binary_tree", "二叉树", "保留专题说明。\n" + question(124)),
    ], "graph")
    categories = "- [x] 字典树（72）\n- [ ] 图（209）\n- [ ] 二叉树（229）\n"
    result = {**ACCEPTED, "finished": verdict != "unfinished", "status_msg": "Wrong Answer" if verdict == "wrong" else "Accepted", "timedOut": verdict == "timeout"}
    if verdict == "bad-state":
        result["state"] = "FAILURE"
    elif verdict == "missing-finished":
        result.pop("finished")
    elif verdict == "missing-timeout":
        result.pop("timedOut")
    output = run_plan(**data, action="advance", categories=categories, id="841", verdict=result)
    if verdict != "accepted":
        assert "error" in output
        return
    progress = output["result"]
    assert question(841, True) in progress["plansByPath"]["plans/graph.md"]
    assert question(999, locked=True) in progress["plansByPath"]["plans/graph.md"]
    assert progress["plansByPath"]["plans/trie.md"] == data["plans"]["plans/trie.md"]
    assert progress["topicCompleted"] is last
    assert progress["next"]["id"] == ("124" if last else "133")
    assert ("- [x] 图（209）" in progress["categoriesText"]) is last
    assert "- [ ] 二叉树（229）" in progress["categoriesText"]
    assert progress["plansByPath"]["plans/graph.md"] == data["plans"]["plans/graph.md"].replace(
        question(841), question(841, True),
    )
    assert progress["plansByPath"]["plans/binary_tree.md"] == data["plans"]["plans/binary_tree.md"]
    if last:
        assert "当前专题：[二叉树](plans/binary_tree.md)" in progress["indexText"]
    else:
        assert "下一题：133." in progress["indexText"]
    updated = {"index": progress["indexText"], "plans": progress["plansByPath"]}
    assert run_plan(**updated, action="next")["result"]["id"] == progress["next"]["id"]
    assert run_plan(**updated, action="advance", categories=progress["categoriesText"], id="841", verdict=result)["result"] == progress


@settings(max_examples=100, derandomize=True)
@given(scenario=st.sampled_from(["partial", "next-topic", "complete", "noncurrent"]))
@example(scenario="partial")
@example(scenario="next-topic")
@example(scenario="complete")
@example(scenario="noncurrent")
def test_progress_summary_stays_in_index_and_only_target_checkbox_changes(scenario: str) -> None:
    graph_questions = question(841) + "\n" + question(999, locked=True)
    if scenario == "partial":
        graph_questions += "\n" + question(133)
    data = workspace([
        ("trie", "Trie（字典树）", question(208, True)),
        ("graph", "图", "本专题讨论连通关系。\n" + graph_questions),
        ("binary_tree", "二叉树", "待练习的数据结构包括节点和边。\n"
         + question(124, scenario == "complete")),
    ], "graph")
    categories = "- [x] 字典树（72）\n- [ ] 图（209）\n- [ ] 二叉树（229）\n"
    number = 124 if scenario == "noncurrent" else 841
    path = "plans/binary_tree.md" if scenario == "noncurrent" else "plans/graph.md"
    progress = run_plan(**data, action="advance", categories=categories,
                        id=str(number), verdict=ACCEPTED)["result"]
    assert progress["plansByPath"] == {
        **data["plans"], path: data["plans"][path].replace(question(number), question(number, True)),
    }
    expected_next = {"partial": "133", "next-topic": "124", "complete": None, "noncurrent": "841"}[scenario]
    assert (progress["next"]["id"] if progress["next"] else None) == expected_next
    assert progress["topicCompleted"] is (scenario != "partial")
    if scenario == "noncurrent":
        assert progress["indexText"] == data["index"]
        assert "- [x] 二叉树（229）" in progress["categoriesText"]
    else:
        marker = {
            "partial": "当前专题：[图](plans/graph.md)。下一题：133. 题目133，非 Plus。",
            "next-topic": "当前专题：[二叉树](plans/binary_tree.md)。下一题：124. 题目124，非 Plus。",
            "complete": "当前专题：无。下一专题待选择。",
        }[scenario]
        assert progress["indexText"] == data["index"].replace(
            "当前专题：[图](plans/graph.md)。保留备注。", marker,
        )
        if scenario == "partial":
            assert progress["categoriesText"] == categories
        else:
            assert "- [x] 图（209）" in progress["categoriesText"]
    updated = {"index": progress["indexText"], "plans": progress["plansByPath"]}
    following = run_plan(**updated, action="next")["result"]
    assert (following["id"] if following else None) == expected_next
    assert run_plan(**updated, action="advance", categories=progress["categoriesText"],
                    id=str(number), verdict=ACCEPTED)["result"] == progress


TOPICS = [
    ("trie", "Trie（字典树）", 208), ("segment_tree", "线段树", 307),
    ("monotonic_stack", "单调栈", 739), ("sliding_window", "滑动窗口", 239),
    ("binary_search", "二分查找", 704), ("heap", "堆（优先队列）", 502),
    ("greedy", "贪心", 630), ("dynamic_programming", "动态规划", 97),
    ("backtracking", "回溯", 1239), ("binary_tree", "二叉树", 124), ("graph", "图", 841),
]


@settings(max_examples=100, derandomize=True)
@given(scenario=st.sampled_from(["208", "502", "1804", "future-partial", "future-complete"]))
@example(scenario="208")
@example(scenario="502")
@example(scenario="1804")
@example(scenario="future-partial")
@example(scenario="future-complete")
def test_noncurrent_submission_preserves_all_other_files_and_index(scenario: str) -> None:
    current = 8 if scenario.startswith("future") else 10
    topics = []
    rows = []
    for index, (category, title, number) in enumerate(TOPICS):
        status = "保留专题说明。"
        text = status + "\n" + question(number, index < current)
        if index == 0:
            text += "\n" + question(1804, locked=True)
        if index == 10 and scenario == "future-partial":
            text += "\n" + question(133)
        topics.append((category, title, text))
        label = "字典树" if index == 0 else title
        display = "堆" if index == 5 else label
        row = f"- [{'x' if index < current else ' '}] {label}（100）"
        if index < current:
            row += f"—— 已完成 [{display}专题计划](plans/{category}.md)"
        rows.append(row)
    data = workspace(topics, TOPICS[current][0])
    categories = "当前字典树、堆专题已完成，其余暂未勾选。\n" + "\n".join(rows)
    selected = "841" if scenario.startswith("future") else scenario
    progress = run_plan(**data, action="advance", categories=categories, id=selected, verdict=ACCEPTED)["result"]
    path = "plans/graph.md" if scenario.startswith("future") else "plans/heap.md" if selected == "502" else "plans/trie.md"
    expected = data["plans"][path].replace(f"- [ ] [{selected}.", f"- [x] [{selected}.").replace(f"- [ ] 🔒 [{selected}.", f"- [x] 🔒 [{selected}.")
    if scenario != "future-complete":
        assert progress["categoriesText"] == categories
    assert progress["indexText"] == data["index"]
    assert progress["plansByPath"] == {**data["plans"], path: expected}
    assert progress["next"]["id"] == str(TOPICS[current][2])


@settings(max_examples=100, derandomize=True)
@given(in_summary=st.booleans(), linked=st.booleans())
@example(in_summary=True, linked=True)
@example(in_summary=False, linked=False)
def test_heap_completion_uses_canonical_category_label_and_file_link(in_summary: bool, linked: bool) -> None:
    data = workspace([("heap", "堆（优先队列）", question(502)), ("graph", "图", question(841))], "heap")
    categories = "当前字典树" + ("、堆" if in_summary else "") + "专题已完成，其余暂未勾选。\n- [ ] 堆（优先队列）（241）"
    if linked:
        categories += "—— 已完成 [堆专题计划](plans/heap.md)"
    categories += "\n- [ ] 图（209）\n"
    progress = run_plan(**data, action="advance", categories=categories, id="502", verdict=ACCEPTED)["result"]
    assert progress["categoriesText"].splitlines()[0].count("堆") == 1
    assert "[堆专题计划](plans/heap.md)" in progress["categoriesText"]
    assert "[堆（优先队列）专题计划]" not in progress["categoriesText"]


@settings(max_examples=100, derandomize=True)
@given(following=st.booleans(), no_current=st.booleans(), missing_category=st.booleans())
@example(following=False, no_current=False, missing_category=False)
@example(following=True, no_current=True, missing_category=False)
@example(following=True, no_current=False, missing_category=True)
def test_completion_and_no_current_pointer_do_not_fall_back(
    following: bool, no_current: bool, missing_category: bool,
) -> None:
    topics = [("binary_tree", "二叉树", question(124, no_current) + "\n" + question(999, locked=True))]
    if following:
        topics.append(("graph", "图", question(841)))
    data = workspace(topics, None if no_current else "binary_tree")
    if no_current:
        assert run_plan(**data, argument="")["result"] is None
        next_target = run_plan(**data, action="next")["result"]
        assert (next_target["id"] if next_target else None) == ("841" if following else None)
        return
    progress = run_plan(**data, action="advance", categories="" if missing_category else "- [ ] 二叉树（229）\n", id="124", verdict=ACCEPTED)
    if missing_category:
        assert "error" in progress
    else:
        result = progress["result"]
        assert result["topicCompleted"]
        assert (result["next"]["id"] if result["next"] else None) == ("841" if following else None)
        if not following:
            assert "当前专题：无。" in result["indexText"]
