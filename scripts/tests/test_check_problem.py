import io
import json
from contextlib import redirect_stdout
from pathlib import Path
from subprocess import CompletedProcess, TimeoutExpired
from tempfile import TemporaryDirectory
from threading import Barrier, Event
from unittest.mock import patch

import pytest
from hypothesis import example, given, settings
from hypothesis import strategies as st

from scripts.check_problem import check_problem, main


def create_problem(root: Path, source: str) -> None:
    source_path = root / "libs/trie/problem_1.py"
    test_path = root / "tests/trie/test_1.py"
    source_path.parent.mkdir(parents=True)
    test_path.parent.mkdir(parents=True)
    source_path.write_text(source, encoding="utf-8")
    test_path.write_text("", encoding="utf-8")


def command_index(command: list[str]) -> int:
    return ("pytest", "ruff", "mypy", "libs.trie.problem_1").index(command[2])


@settings(max_examples=100, derandomize=True)
@given(
    codes=st.tuples(*(st.integers(-2, 2) for _ in range(4))),
    guard=st.sampled_from(("normal", "reverse", "comment", "nested", "none", "syntax")),
    output=st.text(alphabet="abc中文\n", max_size=20),
)
@example(codes=(1, 0, 0, 0), guard="normal", output="failed\n")
@example(codes=(0, 0, 0, 0), guard="none", output="")
@example(codes=(0, 0, 0, 0), guard="reverse", output="example\n")
@example(codes=(0, 0, 0, 0), guard="comment", output="")
@example(codes=(0, 0, 0, 0), guard="nested", output="")
@example(codes=(1, 1, 1, 1), guard="syntax", output="syntax error\n")
def test_report_preserves_each_result_and_failure(
    codes: tuple[int, int, int, int], guard: str, output: str
) -> None:
    sources = {
        "normal": 'if __name__ == "__main__":\n    print(1)\n',
        "reverse": 'if "__main__" == __name__:\n    print(1)\n',
        "comment": '# if __name__ == "__main__":\n',
        "nested": 'def local():\n    if __name__ == "__main__":\n        print(1)\n',
        "none": "value = 1\n",
        "syntax": "def invalid(\n",
    }
    has_examples = guard in ("normal", "reverse", "syntax")
    count = 4 if has_examples else 3
    results = [CompletedProcess([], code, output, f"error {i}") for i, code in enumerate(codes)]
    with TemporaryDirectory() as directory:
        root = Path(directory)
        create_problem(root, sources[guard])
        with patch(
            "scripts.check_problem.subprocess.run",
            side_effect=lambda command, **kwargs: results[command_index(command)],
        ):
            report = check_problem(root, "trie", "1")
    assert report["success"] is all(code == 0 for code in codes[:count])
    for item, code, i in zip(report["checks"][:count], codes[:count], range(count), strict=True):
        assert item["returncode"] == code
        assert item["status"] == ("passed" if code == 0 else "failed")
        assert item["stdout"] == output
        assert item["stderr"] == f"error {i}"
    if not has_examples:
        assert report["checks"][-1]["status"] == "not_applicable"
        assert report["checks"][-1]["returncode"] is None


@settings(max_examples=100, derandomize=True)
@given(position=st.integers(0, 3), output=st.text(alphabet="abc中文\n", max_size=20))
@example(position=0, output="partial\n")
@example(position=3, output="")
def test_timeout_preserves_partial_output_and_continues(position: int, output: str) -> None:
    results: list[CompletedProcess[str] | TimeoutExpired] = [
        CompletedProcess([], 0, str(i), "") for i in range(4)
    ]
    results[position] = TimeoutExpired([], 30, output.encode(), b"timeout detail")

    def run(command: list[str], **kwargs: object) -> CompletedProcess[str]:
        result = results[command_index(command)]
        if isinstance(result, TimeoutExpired):
            raise result
        return result

    with TemporaryDirectory() as directory:
        root = Path(directory)
        create_problem(root, 'if __name__ == "__main__":\n    print(1)\n')
        with patch("scripts.check_problem.subprocess.run", side_effect=run):
            report = check_problem(root, "trie", "1")
    assert report["success"] is False
    for i, item in enumerate(report["checks"]):
        assert item["status"] == ("timeout" if i == position else "passed")
        assert item["stdout"] == (output if i == position else str(i))
    assert report["checks"][position]["stderr"] == "timeout detail"
    assert report["checks"][position]["returncode"] is None


@settings(max_examples=100, derandomize=True, deadline=None)
@given(
    ordering=st.lists(st.integers(0, 3), min_size=4, max_size=4, unique=True),
    outcome=st.sampled_from(("passed", "failed", "timeout")),
    position=st.integers(0, 3),
    examples=st.booleans(),
)
@example(ordering=[3, 2, 1, 0], outcome="passed", position=0, examples=True)
@example(ordering=[3, 1, 0, 2], outcome="failed", position=1, examples=True)
@example(ordering=[2, 1, 3, 0], outcome="timeout", position=1, examples=True)
@example(ordering=[2, 1, 0, 3], outcome="timeout", position=0, examples=False)
def test_checks_run_concurrently_and_preserve_report_order(
    ordering: list[int], outcome: str, position: int, examples: bool,
) -> None:
    count = 4 if examples else 3
    completion_order = [index for index in ordering if index < count]
    started = Barrier(count, timeout=2)
    permits = [Event() for _ in range(count)]
    permits[completion_order[0]].set()
    completed: list[int] = []

    def run(command: list[str], **kwargs: object) -> CompletedProcess[str]:
        index = command_index(command)
        assert kwargs["timeout"] == 30
        started.wait()
        assert permits[index].wait(2), "其他检查没有独立完成"
        completed.append(index)
        following = completion_order.index(index) + 1
        if following < count:
            permits[completion_order[following]].set()
        if index == position and outcome == "timeout":
            raise TimeoutExpired(command, 30, f"output {index}".encode(), f"error {index}".encode())
        return CompletedProcess(
            command, int(index == position and outcome == "failed"),
            f"output {index}", f"error {index}",
        )

    with TemporaryDirectory() as directory:
        root = Path(directory)
        create_problem(root, 'if __name__ == "__main__":\n    print(1)\n' if examples else "value = 1\n")
        with patch("scripts.check_problem.subprocess.run", side_effect=run):
            report = check_problem(root, "trie", "1")

    assert completed == completion_order
    assert report["success"] is (outcome == "passed" or position >= count)
    assert [item["name"] for item in report["checks"]] == ["pytest", "ruff", "mypy", "examples"]
    for index, item in enumerate(report["checks"][:count]):
        status = outcome if index == position else "passed"
        assert item["status"] == status
        assert item["returncode"] == (None if status == "timeout" else int(status == "failed"))
        assert item["stdout"] == f"output {index}"
        assert item["stderr"] == f"error {index}"
    if not examples:
        assert report["checks"][-1]["status"] == "not_applicable"
        assert report["checks"][-1]["returncode"] is None


@settings(max_examples=100, derandomize=True)
@given(
    arguments=st.sampled_from(
        (
            ("../trie", "1"),
            ("trie/a", "1"),
            ("", "1"),
            ("trie", "0"),
            ("trie", "-1"),
            ("trie", "01"),
            ("trie", "1/2"),
        )
    )
)
def test_invalid_target_never_launches_checks(arguments: tuple[str, str]) -> None:
    with TemporaryDirectory() as directory:
        with patch("scripts.check_problem.subprocess.run") as process:
            with pytest.raises(ValueError):
                check_problem(Path(directory), *arguments)
            process.assert_not_called()


@settings(max_examples=100, derandomize=True)
@given(missing=st.sampled_from(("libs/trie/problem_1.py", "tests/trie/test_1.py")))
def test_missing_target_never_launches_checks(missing: str) -> None:
    with TemporaryDirectory() as directory:
        root = Path(directory)
        create_problem(root, "value = 1\n")
        (root / missing).unlink()
        with patch("scripts.check_problem.subprocess.run") as process:
            with pytest.raises(FileNotFoundError):
                check_problem(root, "trie", "1")
            process.assert_not_called()


@settings(max_examples=100, derandomize=True)
@given(code=st.integers(-2, 2))
@example(code=1)
@example(code=0)
def test_cli_exit_status_matches_aggregate_report(code: int) -> None:
    with TemporaryDirectory() as directory:
        root = Path(directory)
        create_problem(root, "value = 1\n")
        output = io.StringIO()
        results = [
            CompletedProcess([], code, "test result", ""),
            CompletedProcess([], 0, "", ""),
            CompletedProcess([], 0, "", ""),
        ]
        with patch("scripts.check_problem.ROOT", root):
            with patch("scripts.check_problem.sys.argv", ["check_problem.py", "trie", "1"]):
                with patch(
                    "scripts.check_problem.subprocess.run",
                    side_effect=lambda command, **kwargs: results[command_index(command)],
                ):
                    with redirect_stdout(output):
                        exit_code = main()
    report = json.loads(output.getvalue())
    assert exit_code == (0 if code == 0 else 1)
    assert report["success"] is (code == 0)
    assert report["checks"][0]["stdout"] == "test result"
