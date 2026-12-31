"""在当前 Python 环境中检查单题，输出各项结果；不判题、不修改进度、不提交 Git。"""

import argparse
import ast
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import TypedDict

ROOT = Path(__file__).resolve().parents[1]


class CheckResult(TypedDict):
    name: str
    status: str
    returncode: int | None
    stdout: str
    stderr: str


class CheckReport(TypedDict):
    category: str
    problem_id: str
    success: bool
    checks: list[CheckResult]


def has_main(source: str) -> bool:
    try:
        nodes = ast.parse(source).body
    except SyntaxError:
        # 语法错误仍执行模块，让错误进入检查报告。
        return True
    for node in nodes:
        if not isinstance(node, ast.If) or not isinstance(node.test, ast.Compare):
            continue
        test = node.test
        if len(test.ops) != 1 or not isinstance(test.ops[0], ast.Eq):
            continue
        for name, value in ((test.left, test.comparators[0]), (test.comparators[0], test.left)):
            if (
                isinstance(name, ast.Name)
                and name.id == "__name__"
                and isinstance(value, ast.Constant)
                and value.value == "__main__"
            ):
                return True
    return False


def text(output: str | bytes | None) -> str:
    return output.decode("utf-8", errors="replace") if isinstance(output, bytes) else output or ""


def check_problem(root: Path, category: str, problem_id: str) -> CheckReport:
    if not re.fullmatch(r"[a-z][a-z0-9]*(?:_[a-z0-9]+)*", category):
        raise ValueError("专题须为英文 snake_case")
    if not re.fullmatch(r"[1-9][0-9]*", problem_id):
        raise ValueError("题号须为正整数")
    source_path = f"libs/{category}/problem_{problem_id}.py"
    test_path = f"tests/{category}/test_{problem_id}.py"
    for path in (source_path, test_path):
        if not (root / path).is_file():
            raise FileNotFoundError(f"文件不存在：{path}")
    commands = [
        ("pytest", [sys.executable, "-m", "pytest", "-q", test_path]),
        ("ruff", [sys.executable, "-m", "ruff", "check", source_path, test_path]),
        ("mypy", [sys.executable, "-m", "mypy", source_path, test_path]),
    ]
    examples = has_main((root / source_path).read_text(encoding="utf-8"))
    if examples:
        commands.append(
            ("examples", [sys.executable, "-m", f"libs.{category}.problem_{problem_id}"])
        )

    def run_check(command: tuple[str, list[str]]) -> CheckResult:
        name, arguments = command
        try:
            result = subprocess.run(arguments, cwd=root, capture_output=True, text=True, timeout=30)
        except subprocess.TimeoutExpired as error:
            return {
                "name": name,
                "status": "timeout",
                "returncode": None,
                "stdout": text(error.stdout),
                "stderr": text(error.stderr),
            }
        return {
            "name": name,
            "status": "passed" if result.returncode == 0 else "failed",
            "returncode": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
        }

    with ThreadPoolExecutor(max_workers=len(commands)) as executor:
        checks = list(executor.map(run_check, commands))
    if not examples:
        checks.append(
            {
                "name": "examples",
                "status": "not_applicable",
                "returncode": None,
                "stdout": "",
                "stderr": "模块没有顶层 __main__ 入口",
            }
        )
    return {
        "category": category,
        "problem_id": problem_id,
        "success": all(item["status"] in ("passed", "not_applicable") for item in checks),
        "checks": checks,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("category", help="专题英文 snake_case")
    parser.add_argument("problem_id", help="正整数题号")
    arguments = parser.parse_args()
    try:
        report = check_problem(ROOT, arguments.category, arguments.problem_id)
    except (ValueError, FileNotFoundError) as error:
        parser.error(str(error))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["success"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
