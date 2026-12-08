from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.monotonic_stack.problem_739 import Solution

LIMIT = 10**5


def reference(temperatures: list[int]) -> list[int]:
    # 按温度记录最近日期，独立于单调栈实现。
    next_day = [len(temperatures)] * 101
    answer = [0] * len(temperatures)
    for day in range(len(temperatures) - 1, -1, -1):
        temperature = temperatures[day]
        warmer_day = min(
            (next_day[value] for value in range(temperature + 1, 101)),
            default=len(temperatures),
        )
        if warmer_day < len(temperatures):
            answer[day] = warmer_day - day
        next_day[temperature] = day
    return answer


@settings(max_examples=100, derandomize=True, deadline=None)
@given(temperatures=st.lists(st.integers(30, 100), min_size=1, max_size=LIMIT))
@example(temperatures=[73, 74, 75, 71, 69, 72, 76, 73])
@example(temperatures=[30, 40, 50, 60])
@example(temperatures=[30, 60, 90])
@example(temperatures=[30])
@example(temperatures=[100])
@example(temperatures=[30] * LIMIT)
@example(temperatures=[100] * LIMIT)
@example(temperatures=[30] * (LIMIT - 1) + [100])
@example(temperatures=[30, 100] * (LIMIT // 2))
@example(temperatures=list(range(30, 101)))
@example(temperatures=list(range(100, 29, -1)))
@example(temperatures=[70, 70, 71])
@example(temperatures=[70, 69, 70, 72, 71, 73])
def test_daily_temperatures_matches_reference(temperatures: list[int]) -> None:
    expected = reference(temperatures)
    assert Solution().dailyTemperatures(temperatures.copy()) == expected
