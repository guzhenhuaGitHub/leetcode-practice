import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from hypothesis import example, given, settings
from hypothesis import strategies as st

NODE_HARNESS = r"""
import { readFileSync } from 'node:fs';
import { submitLeetCodeProblem } from './scripts/submit_leetcode_problem.mjs';
const config = JSON.parse(readFileSync(0, 'utf8'));
const calls = [];
let closed = false, clock = 0, checks = 0;
const originalTimeout = globalThis.setTimeout;
Date.now = () => clock;
globalThis.setTimeout = (fn, ms) => {
    if (ms <= 1000 || config.scenario === 'submit-timeout'
        || (config.scenario === 'check-request-timeout'
            && calls.some(call => call.path.endsWith('/submit/')))) {
        clock += ms;
        return originalTimeout(fn, 0);
    }
    return originalTimeout(fn, ms);
};
globalThis.document = { cookie: config.scenario === 'no-csrf' ? '' : 'csrftoken=test-only' };
globalThis.fetch = async (path, options) => {
    const body = options.body ? JSON.parse(options.body) : null;
    calls.push({path, method: options.method, credentials: options.credentials, body});
    let data, status = 200;
    if (path === '/graphql/') {
        data = {data: {
            userStatus: {isSignedIn: config.scenario !== 'logged-out'},
            question: {
                questionFrontendId: config.scenario === 'wrong-question' ? '630' : '871',
                questionId: '902', titleSlug: 'minimum-number-of-refueling-stops',
                codeSnippets: [{langSlug: config.scenario === 'unsupported-language' ? 'java' : 'python3'}],
            },
        }};
    } else if (path.endsWith('/submit/')) {
        if (config.scenario === 'submit-network-error') throw new TypeError('Network unavailable');
        if (config.scenario === 'submit-timeout') {
            return await new Promise((resolve, reject) => options.signal.addEventListener('abort',
                () => reject(new Error('Request aborted')), {once: true}));
        }
        status = config.scenario === 'rate-limited' ? 429 : 200;
        data = config.scenario === 'missing-id' ? {error: 'No submission ID'} : {submission_id: config.id};
    } else {
        checks++;
        if (config.scenario === 'check-network-error') throw new TypeError('Check unavailable');
        if (config.scenario === 'check-request-timeout'
            || (config.scenario === 'deadline-request-timeout' && checks > 1)) {
            return await new Promise((resolve, reject) => options.signal.addEventListener('abort',
                () => reject(new Error('Request aborted')), {once: true}));
        }
        if (config.scenario === 'deadline-request-timeout') clock = 58_500;
        if (config.scenario === 'deadline-result') clock = 60_000;
        if (['timeout', 'deadline-request-timeout'].includes(config.scenario)
            || checks <= config.pending) {
            data = {state: 'PENDING', finished: false};
        } else if (config.scenario === 'judge-failure') {
            data = {state: 'FAILURE', finished: false};
        } else {
            const verdict = config.scenario === 'wrong-answer' ? 'Wrong Answer'
                : config.scenario === 'compile-error' ? 'Compile Error' : 'Accepted';
            data = {state: 'SUCCESS', finished: true, status_msg: verdict,
                lang: 'python3', total_correct: verdict === 'Accepted' ? 198 : 0,
                total_testcases: 198, status_runtime: '9 ms', status_memory: '19.6 MB'};
        }
    }
    return {ok: status === 200, status, json: async () => data};
};
const tab = {
    run: async (fn, options) => fn({page: {goto: async () => {}}}, ...options.args),
    evaluate: async code => eval(code),
    close: async () => {
        closed = true;
        if (config.cleanupFailure) throw new Error('Close unavailable');
    },
};
const browser = {open: async () => tab};
let result, error;
try {
    result = await submitLeetCodeProblem(browser, config.slug, config.path);
} catch (caught) {
    error = {message: caught.message, submissionId: caught.submissionId,
        url: caught.url, submissionAttempted: caught.submissionAttempted,
        cleanupWarning: caught.cleanupWarning};
}
console.log(JSON.stringify({result, error, calls, closed}));
"""


def run_submission(
    source: str,
    *,
    scenario: str = "accepted",
    submission_id: int = 763920818,
    pending: int = 0,
    cleanup_failure: bool = False,
) -> dict[str, Any]:
    with TemporaryDirectory() as directory:
        path = Path(directory) / "problem_871.py"
        path.write_text(source, encoding="utf-8")
        completed = subprocess.run(
            ["node", "--input-type=module", "-e", NODE_HARNESS],
            input=json.dumps(
                {
                    "scenario": scenario,
                    "id": submission_id,
                    "pending": pending,
                    "cleanupFailure": cleanup_failure,
                    "slug": "minimum-number-of-refueling-stops",
                    "path": str(path),
                }
            ),
            capture_output=True,
            text=True,
            check=True,
            timeout=10,
        )
        assert path.read_text(encoding="utf-8") == source
        return json.loads(completed.stdout)


@settings(max_examples=100, derandomize=True)
@given(
    description=st.text(),
    amount=st.integers(),
    reverse_guard=st.booleans(),
    quote=st.sampled_from(["'", '"']),
    inline_header=st.booleans(),
)
@example(description="中文题面\nif __name__ == '__main__':", amount=0,
         reverse_guard=False, quote="'", inline_header=False)
@example(description="", amount=-1, reverse_guard=True, quote='"', inline_header=True)
def test_submission_preserves_solution_without_local_entrypoint(
    description: str, amount: int, reverse_guard: bool, quote: str, inline_header: bool
) -> None:
    main = f"{quote}__main__{quote}"
    guard = f"{main} == __name__" if reverse_guard else f"__name__ == {main}"
    separator = "; " if inline_header else "\n"
    source = (
        f"{description!r}{separator}from __future__ import annotations\n"
        "from dataclasses import dataclass\n\n"
        "@dataclass\nclass Helper:\n"
        f"    amount: int = {amount}\n\n"
        "class Solution:\n"
        "    def answer(self, number: int) -> int:\n"
        "        if __name__ == '__main__':\n"
        "            return -1\n"
        "        return Helper().amount + number\n\n"
        f"if {guard}:\n"
        "    raise RuntimeError('Local examples must not execute')\n"
    )
    output = run_submission(source, pending=1)
    submissions = [call for call in output["calls"] if call["path"].endswith("/submit/")]
    assert len(submissions) == 1
    assert submissions[0]["body"]["question_id"] == "902"
    assert submissions[0]["body"]["lang"] == "python3"
    assert all(call["credentials"] == "same-origin" for call in output["calls"])
    namespace: dict[str, Any] = {"__name__": "__main__"}
    exec(submissions[0]["body"]["typed_code"], namespace)
    assert namespace.get("__doc__") is None
    assert namespace["Solution"]().answer(2) == -1
    namespace["__name__"] = "submitted_solution"
    assert namespace["Solution"]().answer(2) == amount + 2
    assert output["result"]["status_msg"] == "Accepted"
    assert output["result"]["total_correct"] == 198
    assert output["closed"]


@settings(max_examples=100, derandomize=True)
@given(value=st.integers(-1000, 1000), multiline=st.booleans(), inline=st.booleans())
@example(value=-1000, multiline=True, inline=False)
@example(value=1000, multiline=False, inline=True)
def test_submission_uses_injected_tree_node(value: int, multiline: bool, inline: bool) -> None:
    from libs.binary_tree.tree_node import TreeNode

    tree_import = (
        "from libs.binary_tree.tree_node import (\n    TreeNode,\n)"
        if multiline else "from libs.binary_tree.tree_node import TreeNode"
    )
    separator = "; " if inline and not multiline else "\n"
    source = (
        tree_import + separator + "from collections import Counter\n"
        "class Solution:\n"
        "    def make(self, value):\n"
        "        return TreeNode(Counter([value])[value], TreeNode(value))\n"
    )
    output = run_submission(source)
    requests = [call for call in output["calls"] if call["path"].endswith("/submit/")]

    class RuntimeNode(TreeNode):
        pass

    namespace: dict[str, Any] = {"TreeNode": RuntimeNode}
    exec(requests[0]["body"]["typed_code"], namespace)
    root = namespace["Solution"]().make(value)
    assert isinstance(root, RuntimeNode)
    assert isinstance(root.left, RuntimeNode)
    assert root.val == 1
    assert root.left.val == value
    assert root.right is None


@settings(max_examples=100, derandomize=True)
@given(value=st.integers(1, 100), multiline=st.booleans(), inline=st.booleans())
@example(value=1, multiline=True, inline=False)
@example(value=100, multiline=False, inline=True)
def test_submission_uses_injected_graph_node(value: int, multiline: bool, inline: bool) -> None:
    from libs.graph.node import Node

    node_import = (
        "from libs.graph.node import (\n    Node,\n)"
        if multiline else "from libs.graph.node import Node"
    )
    separator = "; " if inline and not multiline else "\n"
    source = (
        node_import + separator + "from collections import Counter\n"
        '\"\"\"\n# Definition for a Node.\n'
        "class Node:\n"
        "    def __init__(self, val=0, neighbors=None):\n"
        "        self.val = val\n"
        "        self.neighbors = neighbors if neighbors is not None else []\n"
        '\"\"\"\n'
        "class Solution:\n"
        "    def make(self, value):\n"
        "        return Node(Counter([value])[value], [Node(value)])\n"
    )
    output = run_submission(source)
    requests = [call for call in output["calls"] if call["path"].endswith("/submit/")]

    class RuntimeNode(Node):
        pass

    namespace: dict[str, Any] = {"Node": RuntimeNode}
    exec(requests[0]["body"]["typed_code"], namespace)
    root = namespace["Solution"]().make(value)
    assert isinstance(root, RuntimeNode)
    assert root.val == 1
    assert isinstance(root.neighbors[0], RuntimeNode)
    assert root.neighbors[0].val == value
    assert root.neighbors[0].neighbors == []


SCENARIOS = [
    "accepted", "wrong-answer", "compile-error", "judge-failure", "timeout",
    "logged-out", "wrong-question", "unsupported-language", "no-csrf",
    "rate-limited", "missing-id", "submit-network-error", "submit-timeout", "check-network-error",
    "deadline-request-timeout", "check-request-timeout", "deadline-result",
]


@settings(max_examples=100, derandomize=True)
@given(scenario=st.sampled_from(SCENARIOS), submission_id=st.integers(1, 2**53 - 1))
@example(scenario="accepted", submission_id=1)
@example(scenario="wrong-answer", submission_id=1)
@example(scenario="compile-error", submission_id=1)
@example(scenario="judge-failure", submission_id=1)
@example(scenario="timeout", submission_id=1)
@example(scenario="logged-out", submission_id=1)
@example(scenario="wrong-question", submission_id=1)
@example(scenario="unsupported-language", submission_id=1)
@example(scenario="no-csrf", submission_id=1)
@example(scenario="rate-limited", submission_id=1)
@example(scenario="missing-id", submission_id=1)
@example(scenario="submit-network-error", submission_id=1)
@example(scenario="submit-timeout", submission_id=1)
@example(scenario="check-network-error", submission_id=2**53 - 1)
@example(scenario="deadline-request-timeout", submission_id=1)
@example(scenario="check-request-timeout", submission_id=1)
@example(scenario="deadline-result", submission_id=1)
def test_submission_reports_verdict_without_replaying_requests(
    scenario: str, submission_id: int
) -> None:
    output = run_submission("class Solution:\n    pass\n", scenario=scenario,
                            submission_id=submission_id)
    submissions = [call for call in output["calls"] if call["path"].endswith("/submit/")]
    before_submit = {"logged-out", "wrong-question", "unsupported-language", "no-csrf"}
    assert len(submissions) == (0 if scenario in before_submit else 1)
    assert output["closed"]
    if scenario in {
        "accepted", "wrong-answer", "compile-error", "judge-failure", "timeout",
        "deadline-request-timeout", "deadline-result",
    }:
        result = output["result"]
        assert result["submission_id"] == str(submission_id)
        assert result["url"] == f"https://leetcode.cn/submissions/detail/{submission_id}/"
        if scenario in {"timeout", "deadline-request-timeout", "deadline-result"}:
            assert result["timedOut"] is True
            assert result["finished"] is (scenario == "deadline-result")
            if scenario == "deadline-result":
                assert result["status_msg"] == "Accepted"
        elif scenario == "judge-failure":
            assert result["state"] == "FAILURE"
        else:
            verdict = {"accepted": "Accepted", "wrong-answer": "Wrong Answer",
                       "compile-error": "Compile Error"}[scenario]
            assert result["finished"] is True
            assert result["status_msg"] == verdict
    else:
        assert output["error"]["message"]
        if scenario in {"check-network-error", "check-request-timeout"}:
            assert output["error"]["submissionId"] == str(submission_id)
            assert str(submission_id) in output["error"]["message"]
        elif scenario in {"rate-limited", "missing-id", "submit-network-error", "submit-timeout"}:
            assert output["error"]["submissionAttempted"] is True


@settings(max_examples=100, derandomize=True)
@given(
    scenario=st.sampled_from([
        "accepted", "wrong-answer", "timeout", "logged-out", "check-network-error",
    ]),
    submission_id=st.integers(1, 2**53 - 1),
)
@example(scenario="accepted", submission_id=1)
@example(scenario="wrong-answer", submission_id=1)
@example(scenario="timeout", submission_id=1)
@example(scenario="logged-out", submission_id=1)
@example(scenario="check-network-error", submission_id=1)
def test_cleanup_failure_preserves_submission_outcome(scenario: str, submission_id: int) -> None:
    output = run_submission(
        "class Solution:\n    pass\n", scenario=scenario,
        submission_id=submission_id, cleanup_failure=True,
    )
    submissions = [call for call in output["calls"] if call["path"].endswith("/submit/")]
    assert len(submissions) == (0 if scenario == "logged-out" else 1)
    assert output["closed"]
    if scenario in {"accepted", "wrong-answer", "timeout"}:
        assert "error" not in output
        result = output["result"]
        assert result["submission_id"] == str(submission_id)
        assert result["url"] == f"https://leetcode.cn/submissions/detail/{submission_id}/"
        if scenario == "timeout":
            assert result["timedOut"] is True
            assert result["finished"] is False
        else:
            assert result["finished"] is True
            assert result["status_msg"] == (
                "Accepted" if scenario == "accepted" else "Wrong Answer"
            )
        assert "Close unavailable" in result["cleanupWarning"]
    else:
        error = output["error"]
        expected_message = "未登录" if scenario == "logged-out" else "Check unavailable"
        assert expected_message in error["message"]
        assert "Close unavailable" in error["cleanupWarning"]
        if scenario == "check-network-error":
            assert error["submissionId"] == str(submission_id)
            assert error["submissionAttempted"] is True
