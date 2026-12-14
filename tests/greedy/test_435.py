from bisect import bisect_right

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.greedy.problem_435 import Solution

MAX_SIZE = 10**5
MIN_VALUE, MAX_VALUE = -(5 * 10**4), 5 * 10**4


def reference_removals(intervals: list[list[int]]) -> int:
    ordered = sorted(intervals, key=lambda interval: interval[1])
    ends = [end for _, end in ordered]
    retained = [0]
    for index, (start, _) in enumerate(ordered):
        previous = bisect_right(ends, start, hi=index)
        retained.append(max(retained[-1], retained[previous] + 1))
    return len(intervals) - retained[-1]


@st.composite
def interval(draw: st.DrawFn) -> list[int]:
    start = draw(st.integers(MIN_VALUE, MAX_VALUE - 1))
    end = draw(st.integers(start + 1, MAX_VALUE))
    return [start, end]


@settings(max_examples=100, derandomize=True)
@given(intervals=st.lists(interval(), min_size=1, max_size=MAX_SIZE))
@example(intervals=[[1, 2], [2, 3], [3, 4], [1, 3]])
@example(intervals=[[1, 2], [1, 2], [1, 2]])
@example(intervals=[[1, 2], [2, 3]])
@example(intervals=[[MIN_VALUE, MAX_VALUE]])
@example(intervals=[[MIN_VALUE, MIN_VALUE + 1]])
@example(intervals=[[MAX_VALUE - 1, MAX_VALUE]])
@example(intervals=[[0, 10], [1, 2], [2, 3], [3, 4]])
@example(intervals=[[0, 3], [0, 1], [0, 2]])
@example(intervals=[[2, 3], [0, 3], [1, 3]])
@example(intervals=[[2, 4], [0, 2], [1, 3]])
@example(intervals=[[-index - 1, index + 1] for index in range(MAX_VALUE)])
@example(intervals=[[MIN_VALUE, MAX_VALUE] for _ in range(MAX_SIZE)])
@example(intervals=[[start, start + 1] for start in range(MIN_VALUE, MAX_VALUE)])
@example(
    intervals=[[start, start + 1] for start in range(MAX_VALUE - 1, MIN_VALUE - 1, -1)]
)
def test_minimum_removals_match_interval_scheduling_model(
    intervals: list[list[int]],
) -> None:
    expected = reference_removals(intervals)
    assert Solution().eraseOverlapIntervals([pair.copy() for pair in intervals]) == expected
