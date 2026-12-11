from bisect import insort

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.heap.problem_703 import KthLargest

MAX_SIZE = 10**4
MIN_VALUE, MAX_VALUE = -(10**4), 10**4


@st.composite
def cases(draw: st.DrawFn) -> tuple[int, list[int], list[int]]:
    values = st.integers(MIN_VALUE, MAX_VALUE)
    nums = draw(st.lists(values, min_size=0, max_size=MAX_SIZE))
    k = draw(st.integers(1, len(nums) + 1))
    additions = draw(st.lists(values, min_size=1, max_size=MAX_SIZE))
    return k, nums, additions


@settings(max_examples=100, derandomize=True)
@given(case=cases())
@example(case=(3, [4, 5, 8, 2], [3, 5, 10, 9, 4]))
@example(case=(4, [7, 7, 7, 7, 8, 3], [2, 10, 9, 9]))
@example(case=(1, [], [MIN_VALUE, MAX_VALUE, 0]))
@example(case=(1, [], [MAX_VALUE]))
@example(case=(2, [MAX_VALUE], [MIN_VALUE, 0, MAX_VALUE]))
@example(case=(3, [5, 5, 5], [5, 4, 6, 6, 6]))
@example(case=(3, [-3, -2], [-1, -4, 0]))
@example(case=(1, [MIN_VALUE] * MAX_SIZE, [MAX_VALUE]))
@example(case=(MAX_SIZE + 1, [MAX_VALUE] * MAX_SIZE, [MIN_VALUE, MAX_VALUE]))
@example(case=(MAX_SIZE, [MIN_VALUE] * MAX_SIZE, [MAX_VALUE] * MAX_SIZE))
@example(case=(1, [], [MIN_VALUE] * MAX_SIZE))
def test_stream_kth_largest_matches_reference(
    case: tuple[int, list[int], list[int]],
) -> None:
    k, nums, additions = case
    ordered = sorted(nums)
    stream = KthLargest(k, nums.copy())
    for val in additions:
        insort(ordered, val)
        assert stream.add(val) == ordered[-k]
