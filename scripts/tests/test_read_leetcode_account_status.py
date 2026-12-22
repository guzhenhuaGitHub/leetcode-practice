import json
import subprocess
from typing import Any

from hypothesis import example, given, settings
from hypothesis import strategies as st

HARNESS = r"""
import { readFileSync } from 'node:fs';
import { readLeetCodeAccountStatus } from './scripts/read_leetcode_account_status.mjs';
const config = JSON.parse(readFileSync(0, 'utf8'));
const originalTimeout = globalThis.setTimeout;
globalThis.setTimeout = fn => originalTimeout(fn, 0);
let closed = false;
globalThis.fetch = async (path, options) => {
    const aborted = () => new Promise((resolve, reject) => options.signal.addEventListener('abort', () => reject(new Error('Request aborted')), {once: true}));
    if (config.scenario === 'request-timeout') return aborted();
    const query = JSON.parse(options.body).query;
    const login = query.includes('userStatus');
    let data;
    if (login) {
        data = config.scenario === 'missing-login' ? {} : {userStatus: {isSignedIn: config.scenario !== 'logged-out'}};
    } else {
        data = {};
        for (const [, alias, slug] of query.matchAll(/(\w+):\s*question\(titleSlug:\s*"([^"]+)"\)/g)) {
            const candidate = config.candidates.find(item => item.slug === slug);
            data[alias] = {questionFrontendId: String(candidate.id), translatedTitle: `题目${candidate.id}`, status: config.status, isPaidOnly: config.paid};
        }
        const last = Object.keys(data).at(-1);
        if (config.scenario === 'missing-question') data[last] = null;
        if (config.scenario === 'missing-status') delete data[last].status;
        if (config.scenario === 'missing-paid') delete data[last].isPaidOnly;
        if (config.scenario === 'missing-title') data[last].translatedTitle = '';
        if (config.scenario === 'wrong-id') data[last].questionFrontendId = '0';
        if (config.scenario === 'invalid-status') data[last].status = 'unknown';
    }
    return {ok: config.scenario !== 'http-error', status: 503, json: async () => {
        if (config.scenario === 'json-timeout') return aborted();
        return config.scenario === 'graphql-error' ? {errors: [{message: 'GraphQL unavailable'}]} : {data};
    }};
};
const tab = {
    run: async (fn, options) => fn({page: {goto: async () => {
        if (config.scenario === 'navigation-error') throw new Error('Navigation unavailable');
    }}}, ...options.args),
    evaluate: async code => eval(code),
    close: async () => {closed = true; if (config.cleanupFailure) throw new Error('Close unavailable');},
};
let result, error;
try {
    result = await readLeetCodeAccountStatus({open: async () => tab}, config.candidates);
} catch (caught) {
    error = {message: caught.message, cleanupWarning: caught.cleanupWarning};
}
console.log(JSON.stringify({result, error, closed}));
"""


def run_account(**config: Any) -> dict[str, Any]:
    completed = subprocess.run(
        ["node", "--input-type=module", "-e", HARNESS], input=json.dumps(config),
        capture_output=True, text=True, check=True, timeout=10,
    )
    return json.loads(completed.stdout)


SCENARIOS = [
    "success", "logged-out", "missing-login", "http-error", "graphql-error",
    "missing-question", "missing-status", "missing-paid", "missing-title", "wrong-id",
    "invalid-status", "navigation-error", "request-timeout", "json-timeout",
]


@settings(max_examples=100, derandomize=True)
@given(
    numbers=st.lists(st.integers(1, 10**6), min_size=1, max_size=20, unique=True),
    status=st.sampled_from([None, "ac", "notac"]), paid=st.booleans(),
    scenario=st.sampled_from(SCENARIOS), cleanup_failure=st.booleans(),
)
@example(numbers=[841, 133], status=None, paid=False, scenario="success", cleanup_failure=True)
@example(numbers=[841, 133], status="notac", paid=True, scenario="success", cleanup_failure=False)
@example(numbers=[841, 133], status="ac", paid=False, scenario="missing-status", cleanup_failure=True)
@example(numbers=[841], status=None, paid=False, scenario="logged-out", cleanup_failure=True)
@example(numbers=[841], status=None, paid=False, scenario="missing-login", cleanup_failure=False)
@example(numbers=[841], status=None, paid=False, scenario="request-timeout", cleanup_failure=True)
@example(numbers=[841], status=None, paid=False, scenario="json-timeout", cleanup_failure=False)
@example(numbers=[841], status=None, paid=False, scenario="navigation-error", cleanup_failure=True)
@example(numbers=[841, 133], status=None, paid=False, scenario="missing-question", cleanup_failure=False)
@example(numbers=[841, 133], status=None, paid=False, scenario="missing-paid", cleanup_failure=False)
@example(numbers=[841], status=None, paid=False, scenario="wrong-id", cleanup_failure=False)
@example(numbers=[841], status=None, paid=False, scenario="missing-title", cleanup_failure=False)
@example(numbers=[841], status=None, paid=False, scenario="invalid-status", cleanup_failure=False)
@example(numbers=[841], status=None, paid=False, scenario="graphql-error", cleanup_failure=True)
@example(numbers=[841], status=None, paid=False, scenario="http-error", cleanup_failure=False)
def test_account_returns_complete_truth_or_preserves_failure(
    numbers: list[int], status: str | None, paid: bool, scenario: str, cleanup_failure: bool,
) -> None:
    candidates = [{"id": number, "slug": f"problem-{number}"} for number in numbers]
    output = run_account(candidates=candidates, status=status, paid=paid, scenario=scenario, cleanupFailure=cleanup_failure)
    assert output["closed"]
    if scenario == "success":
        outcome = output["result"]
        assert outcome["questions"] == [
            {"id": str(number), "slug": f"problem-{number}", "title": f"题目{number}", "status": status, "isPaidOnly": paid}
            for number in numbers
        ]
    else:
        assert "result" not in output
        outcome = output["error"]
        assert outcome["message"]
        assert outcome["message"] != "Close unavailable"
    assert ("cleanupWarning" in outcome) is cleanup_failure


@settings(max_examples=100, derandomize=True)
@given(scenario=st.sampled_from(["empty", "duplicate-id", "duplicate-slug", "bad-id", "bad-slug"]))
@example(scenario="duplicate-id")
@example(scenario="duplicate-slug")
def test_invalid_candidates_are_rejected_without_browser_side_effects(scenario: str) -> None:
    candidate: dict[str, Any] = {"id": 841, "slug": "keys-and-rooms"}
    candidates = [candidate]
    if scenario == "empty":
        candidates = []
    elif scenario == "duplicate-id":
        candidates.append({"id": 841, "slug": "another-problem"})
    elif scenario == "duplicate-slug":
        candidates.append({"id": 133, "slug": "keys-and-rooms"})
    elif scenario == "bad-id":
        candidate["id"] = 0
    else:
        candidate["slug"] = "../keys-and-rooms"
    output = run_account(candidates=candidates, status=None, paid=False, scenario="success", cleanupFailure=False)
    assert "error" in output
    assert not output["closed"]
