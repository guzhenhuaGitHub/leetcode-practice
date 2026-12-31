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
            {"name": "pytest", "status": "passed" if success else "failed", "stdout": "printed input: 900 passed in 0.01s\n" + "details" * 1000},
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
            assert [{"name": item["name"], "status": item["status"]} for item in summary["checks"]] == [
                {"name": item["name"], "status": item["status"]} for item in report["checks"]
            ]
            assert "details" * 1000 not in completed.stdout
            assert "counts" not in summary["checks"][0]
            if not success:
                assert summary["checks"][2]["diagnostic"] == "Missing return statement"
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


ARCHIVE_HARNESS = r"""
import {runSubmitWorkflow, summarizeSubmitWorkflow} from './scripts/submit_workflow.mjs';
import {readFileSync} from 'node:fs';
const config = JSON.parse(readFileSync(0, 'utf8'));
process.chdir(config.root);
const index = `当前专题：[测试](plans/test.md)。下一题：${config.historical ? '2. 第二题' : '1. 第一题'}，非 Plus。\n## 专题目录\n1. [测试](plans/test.md)`;
const plan = `## 测试\n - [${config.historical ? 'x' : ' '}] [1. 第一题](https://leetcode.cn/problems/first/)\n - [ ] [2. 第二题](https://leetcode.cn/problems/second/)`;
let submits = 0, checks = 0, reads = 0;
const result = await runSubmitWorkflow({}, config.historical ? '1' : '', {
 read: path => path === 'plan.md' ? index : path === 'categories.md' ? '## 测试' : plan,
 submit: async () => {submits++;return {finished:true,state:'SUCCESS',status_msg:'Accepted',timedOut:false};},
 check: async () => {
  checks++;
  if(config.checkError)throw Error('check failed');
  return {success:true,checks:[{name:'pytest',status:'passed'}],detailsPath:'/tmp/checks.json'};
 },
 problem: async () => {
  reads++;
  if(config.readError)throw Error('source unavailable');
  return {id:'2',title:'第二题',isPaidOnly:false,statementHtml:'中文题面'};
 },
});
console.log(JSON.stringify({result,summary:summarizeSubmitWorkflow(result),submits,checks,reads,index}));
"""


@settings(max_examples=100, derandomize=True, deadline=None)
@given(
    source_exists=st.booleans(), test_exists=st.booleans(), historical=st.booleans(),
    check_error=st.booleans(), read_error=st.booleans(),
)
@example(source_exists=False, test_exists=False, historical=False, check_error=False, read_error=False)
@example(source_exists=True, test_exists=False, historical=False, check_error=False, read_error=False)
@example(source_exists=False, test_exists=True, historical=False, check_error=False, read_error=False)
@example(source_exists=True, test_exists=True, historical=False, check_error=False, read_error=True)
@example(source_exists=True, test_exists=True, historical=True, check_error=True, read_error=True)
def test_existing_archives_skip_remote_read_without_skipping_checks(
    source_exists: bool, test_exists: bool, historical: bool, check_error: bool, read_error: bool,
) -> None:
    with TemporaryDirectory() as directory:
        source = Path(directory) / "libs/test/problem_2.py"
        test = Path(directory) / "tests/test/test_2.py"
        for path, exists, content in (
            (source, source_exists, "user solution\n"),
            (test, test_exists, "user tests\n"),
        ):
            if exists:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content)
        completed = subprocess.run(
            ["node", "--input-type=module", "-e", ARCHIVE_HARNESS],
            input=json.dumps({
                "root": directory, "historical": historical,
                "checkError": check_error, "readError": read_error,
            }),
            text=True, capture_output=True, check=True, timeout=5,
        )
        output: dict[str, Any] = json.loads(completed.stdout)
        complete = source_exists and test_exists
        assert output["submits"] == output["checks"] == 1
        assert output["reads"] == int(not complete)
        result = output["result"]
        assert result["next"]["sourcePath"] == "libs/test/problem_2.py"
        assert result["next"]["testPath"] == "tests/test/test_2.py"
        assert ("error" in result["check"]) is check_error
        if complete:
            assert result["problem"] == {"existing": True}
            assert output["summary"]["problem"] == {"existing": True}
        else:
            assert ("error" in result["problem"]) is read_error
            if not read_error:
                assert result["problem"]["statementHtml"] == "中文题面"
        if historical:
            assert result["updates"] == {}
        else:
            assert "[x] [1." in result["updates"]["plans/test.md"]
        assert source.exists() is source_exists
        assert test.exists() is test_exists
        if source_exists:
            assert source.read_text() == "user solution\n"
        if test_exists:
            assert test.read_text() == "user tests\n"


@settings(max_examples=100, derandomize=True, deadline=None)
@given(size=st.integers(1, 1000), timeout=st.booleans())
@example(size=1, timeout=False)
@example(size=240, timeout=False)
@example(size=241, timeout=False)
@example(size=1000, timeout=True)
def test_check_summary_reports_counts_failures_and_bounded_errors(size: int, timeout: bool) -> None:
    failure = "tests/test_sample.py::test_" + "x" * size
    output = (
        "E   AssertionError: " + "错误" * size + "\n"
        + "\n".join(f"FAILED {failure}{i} - huge case" for i in range(5))
        + "\n5 failed, 2 passed, 1 skipped in 0.25s\n"
    )
    report = {"success": False, "checks": [
        {"name": "pytest", "status": "timeout" if timeout else "failed", "stdout": output, "stderr": ""},
        {"name": "examples", "status": "failed", "stdout": "", "stderr": "Traceback\nValueError: " + "x" * size},
        {"name": "mypy", "status": "failed", "stdout": "intro\nfile.py:1: error: Missing return statement", "stderr": ""},
        {"name": "ruff", "status": "failed", "stdout": "", "stderr": ""},
        {"name": "pytest", "status": "passed", "stdout": "1 xfailed in 0.25s\n", "stderr": ""},
    ]}
    with TemporaryDirectory() as directory:
        executable = Path(directory) / "uv"
        executable.write_text("#!/bin/sh\nprintf '%s' " + shlex.quote(json.dumps(report)) + "\nexit 1\n")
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
            item = summary["checks"][0]
            assert item["counts"] == {"failed": 5, "passed": 2, "skipped": 1}
            assert len(item["failedTests"]) == 3
            assert all(len(name) <= 120 for name in item["failedTests"])
            assert all(name.startswith("tests/test_sample.py::test_") for name in item["failedTests"])
            assert len(item["diagnostic"]) <= 240
            assert item["diagnostic"].startswith("检查超时" if timeout else "AssertionError:")
            assert summary["checks"][1]["diagnostic"].startswith("ValueError:")
            assert len(summary["checks"][1]["diagnostic"]) <= 240
            assert summary["checks"][2]["diagnostic"] == "file.py:1: error: Missing return statement"
            assert summary["checks"][3]["diagnostic"] == "检查失败；详情见 checks.json"
            assert summary["checks"][4]["counts"] == {"xfailed": 1}
            assert "diagnostic" not in summary["checks"][4]
            assert json.loads(path.read_text())["checks"] == report["checks"]
            assert "huge case" not in completed.stdout
        finally:
            path.unlink()
            path.parent.rmdir()
