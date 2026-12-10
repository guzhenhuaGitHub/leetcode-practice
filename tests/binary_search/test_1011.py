from bisect import bisect_right
from itertools import accumulate

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.binary_search.problem_1011 import Solution

MAX_SIZE = 50_000


def reference(weights: list[int], days: int) -> int:
    prefixes = list(accumulate(weights, initial=0))

    def feasible(capacity: int) -> bool:
        position = 0
        for _ in range(days):
            position = bisect_right(prefixes, prefixes[position] + capacity) - 1
            if position == len(weights):
                return True
        return False

    lower, upper = max(weights), prefixes[-1]
    while lower < upper:
        middle = (lower + upper) // 2
        if feasible(middle):
            upper = middle
        else:
            lower = middle + 1
    return lower


@st.composite
def cases(draw: st.DrawFn) -> tuple[list[int], int]:
    weights = draw(st.lists(st.integers(1, 500), min_size=1, max_size=MAX_SIZE))
    days = draw(st.integers(1, len(weights)))
    return weights, days


@settings(max_examples=100, derandomize=True, deadline=None)
@given(case=cases())
@example(case=([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 5))
@example(case=([3, 2, 2, 4, 1, 4], 3))
@example(case=([1, 2, 3, 1, 1], 4))
@example(case=([1], 1))
@example(case=([500], 1))
@example(case=([1, 500, 1], 1))
@example(case=([1, 500, 1], 3))
@example(case=([2, 2, 2], 2))
@example(case=([1, 2, 3, 4], 2))
@example(case=([4, 3, 2, 1], 2))
@example(case=([500, 1, 1, 500], 2))
@example(case=([1] * MAX_SIZE, 1))
@example(case=([1] * MAX_SIZE, MAX_SIZE))
@example(case=([500] * MAX_SIZE, 1))
@example(case=([500] * MAX_SIZE, MAX_SIZE))
@example(case=([1, 500] * (MAX_SIZE // 2), MAX_SIZE // 2))
def test_minimum_capacity_matches_reference(case: tuple[list[int], int]) -> None:
    weights, days = case
    assert Solution().shipWithinDays(weights, days) == reference(weights, days)
