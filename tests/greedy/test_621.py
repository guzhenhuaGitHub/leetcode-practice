from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.greedy.problem_621 import Solution

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
MAX_TASKS = 10**4
MAX_COOLDOWN = 100


def reference_schedule(tasks: list[str], n: int) -> int:
    # 按冷却周期逐轮执行剩余次数最多的任务，不使用闭式计数公式。
    remaining = [tasks.count(letter) for letter in ALPHABET]
    remaining = [count for count in remaining if count]
    elapsed = 0
    while remaining:
        remaining.sort(reverse=True)
        executed = min(len(remaining), n + 1)
        for index in range(executed):
            remaining[index] -= 1
        remaining = [count for count in remaining if count]
        elapsed += n + 1 if remaining else executed
    return elapsed


@settings(max_examples=100, derandomize=True)
@given(
    tasks=st.lists(st.sampled_from(ALPHABET), min_size=1, max_size=MAX_TASKS),
    n=st.integers(0, MAX_COOLDOWN),
)
@example(tasks=["A", "A", "A", "B", "B", "B"], n=2)
@example(tasks=["A", "C", "A", "B", "D", "B"], n=1)
@example(tasks=["A", "A", "A", "B", "B", "B"], n=3)
@example(tasks=["A"], n=0)
@example(tasks=["Z"], n=MAX_COOLDOWN)
@example(tasks=["A", "A"], n=0)
@example(tasks=["A", "A"], n=1)
@example(tasks=["A", "A", "B"], n=1)
@example(tasks=["A", "A", "B", "C"], n=2)
@example(tasks=["A", "A", "B", "B", "C", "C"], n=2)
@example(tasks=["A", "A", "B", "B", "C", "C"], n=3)
@example(tasks=list(ALPHABET), n=MAX_COOLDOWN)
@example(tasks=list(ALPHABET) * 2, n=25)
@example(tasks=list(ALPHABET) * 2, n=26)
@example(tasks=["A"] * MAX_TASKS, n=0)
@example(tasks=["Z"] * MAX_TASKS, n=MAX_COOLDOWN)
@example(tasks=["A", "B"] * (MAX_TASKS // 2), n=1)
@example(tasks=["A", "B"] * (MAX_TASKS // 2), n=MAX_COOLDOWN)
@example(tasks=["A"] * (MAX_TASKS - 1) + ["Z"], n=MAX_COOLDOWN)
@example(tasks=list((ALPHABET * (MAX_TASKS // 26 + 1))[:MAX_TASKS]), n=0)
@example(
    tasks=list((ALPHABET * (MAX_TASKS // 26 + 1))[:MAX_TASKS]),
    n=MAX_COOLDOWN,
)
def test_minimum_intervals_match_cycle_model(tasks: list[str], n: int) -> None:
    expected = reference_schedule(tasks, n)
    result = Solution().leastInterval(tasks.copy(), n)
    assert result == expected
