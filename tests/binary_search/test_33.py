from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.binary_search.problem_33 import Solution

MIN_VALUE, MAX_VALUE = -(10**4), 10**4
MAX_SIZE = 5000


@st.composite
def cases(draw: st.DrawFn) -> tuple[list[int], int]:
    ordered = sorted(
        draw(st.lists(st.integers(MIN_VALUE, MAX_VALUE), min_size=1, max_size=MAX_SIZE, unique=True))
    )
    pivot = draw(st.integers(0, len(ordered) - 1))
    nums = ordered[pivot:] + ordered[:pivot]
    target = draw(st.one_of(st.integers(MIN_VALUE, MAX_VALUE), st.sampled_from(nums)))
    return nums, target


@settings(max_examples=100, derandomize=True, deadline=None)
@given(case=cases())
@example(case=([4, 5, 6, 7, 0, 1, 2], 0))
@example(case=([4, 5, 6, 7, 0, 1, 2], 3))
@example(case=([1], 0))
@example(case=([MIN_VALUE], MIN_VALUE))
@example(case=([MAX_VALUE], MAX_VALUE))
@example(case=([MAX_VALUE], MIN_VALUE))
@example(case=([MIN_VALUE], MAX_VALUE))
@example(case=([2, 1], 1))
@example(case=([2, 1], 2))
@example(case=([1, 2], 2))
@example(case=([3, 1, 2], 3))
@example(case=([2, 3, 1], 1))
@example(case=(list(range(MAX_SIZE)), 0))
@example(case=(list(range(MAX_SIZE)), MAX_SIZE - 1))
@example(case=(list(range(1, MAX_SIZE)) + [0], 0))
@example(case=([MAX_SIZE - 1] + list(range(MAX_SIZE - 1)), MAX_SIZE - 1))
@example(case=(list(range(2500, 5000)) + list(range(2500)), 2499))
@example(case=(list(range(MAX_SIZE)), MAX_VALUE))
@example(case=([MAX_VALUE] + list(range(MIN_VALUE, MIN_VALUE + MAX_SIZE - 1)), MIN_VALUE))
def test_search_matches_reference(case: tuple[list[int], int]) -> None:
    nums, target = case
    expected = next((i for i, value in enumerate(nums) if value == target), -1)
    assert Solution().search(nums, target) == expected
