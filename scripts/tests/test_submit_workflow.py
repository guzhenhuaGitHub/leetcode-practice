import json
import os
import shlex
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from hypothesis import example, given, settings
from hypothesis import strategies as st

HARNESS = r"""
import {runSubmitWorkflow, summarizeSubmitWorkflow} from './scripts/submit_workflow.mjs';
import {readFileSync} from 'node:fs';
const config = JSON.parse(readFileSync(0, 'utf8'));
const index = '当前专题：[测试](plans/test.md)。\n## 专题目录\n1. [测试](plans/test.md)';
const plan = '## 测试\n - [ ] [1. 第一题](https://leetcode.cn/problems/first/)\n - [ ] [2. 第二题](https://leetcode.cn/problems/second/)';
let submits = 0, checks = 0, reads = 0;
let startedCheck, startedRead;
const checking = new Promise(resolve => startedCheck = resolve);
const reading = new Promise(resolve => startedRead = resolve);
const result = await runSubmitWorkflow({}, config.argument, {
 read: path => path === 'plan.md' ? index : path === 'categories.md' ? '## 测试' : plan,
 submit: async () => {submits++;return {finished:true,state:'SUCCESS',status_msg:config.ac?'Accepted':'Wrong Answer',timedOut:false,lang:'python3',pretty_lang:'Python3',cleanupWarning:'提交标签清理失败'};},
 check: async () => {checks++;startedCheck();await reading;if(config.checkError)throw Error('check failed');return {success:false,checks:[{name:'pytest',status:'failed'}],detailsPath:'/tmp/checks.json'};},
 problem: async () => {
  reads++;startedRead();await checking;
  if(config.readError)throw Object.assign(Error('source failed'), {cleanupWarning:'题面标签清理失败'});
  return {id:'2',title:'第二题',isPaidOnly:false,statementHtml:'中文题面',cleanupWarning:'题面标签清理失败'};
 },
});
console.log(JSON.stringify({result,summary:summarizeSubmitWorkflow(result),submits,checks,reads}));
"""


@settings(max_examples=100, derandomize=True, deadline=None)
@given(ac=st.booleans(), check_error=st.booleans(), read_error=st.booleans())
@example(ac=True, check_error=False, read_error=False)
@example(ac=True, check_error=True, read_error=False)
@example(ac=True, check_error=False, read_error=True)
@example(ac=True, check_error=True, read_error=True)
@example(ac=False, check_error=False, read_error=False)
def test_workflow_preserves_independent_results(
    ac: bool, check_error: bool, read_error: bool,
) -> None:
    completed = subprocess.run(
        ["node", "--input-type=module", "-e", HARNESS],
        input=json.dumps({"argument": "", "ac": ac, "checkError": check_error, "readError": read_error}),
        text=True, capture_output=True, check=True, timeout=5,
    )
    output: dict[str, Any] = json.loads(completed.stdout)
    assert output["submits"] == 1
    assert output["checks"] == output["reads"] == int(ac)
    verdict = output["summary"]["verdict"]
    assert verdict["lang"] == "python3"
    assert verdict["pretty_lang"] == "Python3"
    assert verdict["cleanupWarning"] == "提交标签清理失败"
    if not ac:
        assert "updates" not in output["result"]
        return
    result = output["result"]
    assert result["next"]["id"] == "2"
    assert set(result["updates"]) == {"plan.md", "plans/test.md"}
    assert "[x] [1." in result["updates"]["plans/test.md"]
    assert ("error" in result["check"]) is check_error
    assert ("error" in result["problem"]) is read_error
    assert result["problem"]["cleanupWarning"] == "题面标签清理失败"
    assert output["summary"]["problem"]["cleanupWarning"] == "题面标签清理失败"
    if read_error:
        assert result["problem"]["error"] == "source failed"
    if not check_error:
        assert result["check"]["success"] is False
        assert output["summary"]["check"]["detailsPath"] == "/tmp/checks.json"
    assert "statementHtml" not in output["summary"]["problem"]


@settings(max_examples=100, derandomize=True, deadline=None)
@given(success=st.booleans())
def test_check_summary_preserves_full_logs(success: bool) -> None:
    report: dict[str, Any] = {
        "success": success,
        "checks": [
            {"name": "pytest", "status": "passed" if success else "failed", "stdout": "details" * 1000},
            {"name": "ruff", "status": "passed", "stdout": "All checks passed!"},
            {"name": "mypy", "status": "passed" if success else "failed", "stdout": "Missing return statement"},
            {"name": "examples", "status": "passed", "stdout": "None\nNone\nNone\n"},
        ],
    }
    with TemporaryDirectory() as directory:
        executable = Path(directory) / "uv"
        executable.write_text(
            "#!/bin/sh\nprintf '%s' " + shlex.quote(json.dumps(report))
            + f"\nprintf '%s' 'check warning' >&2\nexit {int(not success)}\n"
        )
        executable.chmod(0o700)
        completed = subprocess.run(
            ["node", "--input-type=module", "-e",
             "import {checkPracticeProblem} from './scripts/submit_workflow.mjs';"
             "console.log(JSON.stringify(await checkPracticeProblem({category:'test',id:'2'})));"],
            env={**os.environ, "PATH": directory + os.pathsep + os.environ["PATH"]},
            text=True, capture_output=True, check=True, timeout=5,
        )
        summary = json.loads(completed.stdout)
        path = Path(summary["detailsPath"])
        try:
            details = json.loads(path.read_text())
            assert summary["success"] is success
            assert summary["checks"] == [
                {"name": item["name"], "status": item["status"]} for item in report["checks"]
            ]
            assert "details" * 1000 not in completed.stdout
            assert "Missing return statement" not in completed.stdout
            assert details["checks"] == report["checks"]
            assert details["returncode"] == int(not success)
            assert details["stderr"] == "check warning"
        finally:
            path.unlink()
            path.parent.rmdir()


@settings(max_examples=100, derandomize=True, deadline=None)
@given(completed_topic=st.booleans())
def test_no_submission_for_completed_topic_or_invalid_argument(completed_topic: bool) -> None:
    script = r"""
import {runSubmitWorkflow} from './scripts/submit_workflow.mjs';
const completed = JSON.parse(process.argv[1]);
let calls = 0;
const forbidden = async () => {calls++;throw Error('unexpected side effect');};
let result, error;
try {
 result = await runSubmitWorkflow({}, completed ? '' : 'invalid', {
  read: path => path === 'plan.md'
   ? '当前专题：[测试](plans/test.md)。\n## 专题目录\n1. [测试](plans/test.md)'
   : '## 测试\n - [x] [1. 第一题](https://leetcode.cn/problems/first/)',
  submit: forbidden, check: forbidden, problem: forbidden,
 });
} catch (caught) {error = caught.message;}
console.log(JSON.stringify({calls,result,error}));
"""
    response = subprocess.run(
        ["node", "--input-type=module", "-e", script, json.dumps(completed_topic)],
        text=True, capture_output=True, check=True, timeout=5,
    )
    output = json.loads(response.stdout)
    assert output["calls"] == 0
    if completed_topic:
        assert output["result"]["target"] is None
        assert output["result"]["next"] is None
        assert output["result"]["updates"] == {}
    else:
        assert output["error"]
