import json
import subprocess
from typing import Any

from hypothesis import example, given, settings
from hypothesis import strategies as st

NODE_HARNESS = r"""
import { readFileSync } from 'node:fs';
import { readLeetCodeProblem } from './scripts/read_leetcode_problem.mjs';
const config = JSON.parse(readFileSync(0, 'utf8'));
const originalTimeout = globalThis.setTimeout;
globalThis.setTimeout = fn => originalTimeout(fn, 0);
let closed = false;
globalThis.fetch = async (path, options) => {
    const aborted = () => new Promise((resolve, reject) =>
        options.signal.addEventListener('abort',
            () => reject(new Error('Request aborted')), {once: true}));
    if (config.scenario === 'request-timeout') return aborted();
    return {
        ok: config.scenario !== 'http-error', status: 503,
        json: async () => config.scenario === 'json-timeout' ? aborted() : {
            data: {question: {
                questionFrontendId: String(config.id), translatedTitle: '测试题目',
                translatedContent: config.scenario === 'missing-source' ? '' : '<p>中文题面</p>',
                difficulty: 'Medium', isPaidOnly: false, hints: config.hints,
                codeSnippets: [{langSlug: 'python3', code: 'class Solution:\n    pass\n'}],
            }},
        },
    };
};
globalThis.document = {
    querySelectorAll: () => config.hints.map((hint, index) => ({
        children: [], textContent: `提示 ${index + 1}`,
        parentElement: {innerText: `提示 ${index + 1}\n${hint}`, parentElement: null},
    })),
};
const tab = {
    run: async (fn, options) => fn({page: {goto: async () => {}}}, ...options.args),
    evaluate: async code => eval(code),
    waitForText: async () => {},
    close: async () => {
        closed = true;
        if (config.cleanupFailure) throw new Error('Close unavailable');
    },
};
let result, error;
try {
    result = await readLeetCodeProblem({open: async () => tab}, 'test-problem');
} catch (caught) {
    error = {message: caught.message, cleanupWarning: caught.cleanupWarning};
}
console.log(JSON.stringify({result, error, closed}));
"""


def run_reader(
    scenario: str, question_id: int, hints: list[str], cleanup_failure: bool,
) -> dict[str, Any]:
    completed = subprocess.run(
        ["node", "--input-type=module", "-e", NODE_HARNESS],
        input=json.dumps({
            "scenario": scenario, "id": question_id, "hints": hints,
            "cleanupFailure": cleanup_failure,
        }),
        capture_output=True,
        text=True,
        check=True,
        timeout=10,
    )
    return json.loads(completed.stdout)


@settings(max_examples=100, derandomize=True)
@given(
    scenario=st.sampled_from([
        "success", "http-error", "missing-source", "request-timeout", "json-timeout",
    ]),
    question_id=st.integers(1, 2**31 - 1),
    hints=st.lists(st.text(alphabet="考虑节点路径状态", min_size=1, max_size=30), max_size=3),
    cleanup_failure=st.booleans(),
)
@example(scenario="success", question_id=129, hints=[], cleanup_failure=True)
@example(scenario="success", question_id=113, hints=["考虑路径", "考虑状态"], cleanup_failure=False)
@example(scenario="http-error", question_id=129, hints=[], cleanup_failure=True)
@example(scenario="missing-source", question_id=129, hints=[], cleanup_failure=True)
@example(scenario="request-timeout", question_id=129, hints=[], cleanup_failure=False)
@example(scenario="request-timeout", question_id=129, hints=[], cleanup_failure=True)
@example(scenario="json-timeout", question_id=129, hints=[], cleanup_failure=False)
@example(scenario="json-timeout", question_id=129, hints=[], cleanup_failure=True)
def test_reader_preserves_source_or_failure(
    scenario: str, question_id: int, hints: list[str], cleanup_failure: bool,
) -> None:
    output = run_reader(scenario, question_id, hints, cleanup_failure)
    assert output["closed"]
    if scenario == "success":
        assert "error" not in output
        result = output["result"]
        assert result["id"] == str(question_id)
        assert result["title"] == "测试题目"
        assert result["statementHtml"] == "<p>中文题面</p>"
        assert result["hints"] == hints
        assert result["pythonTemplate"] == "class Solution:\n    pass\n"
        assert result["difficulty"] == "中等"
        assert result["isPaidOnly"] is False
        outcome = result
    else:
        assert "result" not in output
        outcome = output["error"]
        expected = {
            "http-error": "GraphQL HTTP 503",
            "missing-source": "源缺失",
            "request-timeout": "Request aborted",
            "json-timeout": "Request aborted",
        }
        assert expected[scenario] in outcome["message"]
    if cleanup_failure:
        assert "Close unavailable" in outcome["cleanupWarning"]
    else:
        assert "cleanupWarning" not in outcome
