from bisect import bisect_left
from itertools import accumulate

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.sliding_window.problem_209 import Solution

MAX_SIZE = 10**5
MAX_VALUE = 10**4
MAX_TARGET = 10**9


def reference(target: int, nums: list[int]) -> int:
    prefix = list(accumulate(nums, initial=0))
    best = len(nums) + 1
    for start in range(len(nums)):
        end = bisect_left(prefix, prefix[start] + target, lo=start + 1)
        if end <= len(nums):
            best = min(best, end - start)
    return best if best <= len(nums) else 0


@st.composite
def cases(draw: st.DrawFn) -> tuple[int, list[int]]:
    nums = draw(st.lists(st.integers(1, MAX_VALUE), min_size=1, max_size=MAX_SIZE))
    target = draw(st.one_of(st.integers(1, MAX_TARGET), st.sampled_from([
        1, max(nums), sum(nums), min(MAX_TARGET, sum(nums) + 1),
    ])))
    return target, nums


@settings(max_examples=100, derandomize=True, deadline=None)
@given(case=cases())
@example(case=(7, [2, 3, 1, 2, 4, 3]))
@example(case=(4, [1, 4, 4]))
@example(case=(11, [1] * 8))
@example(case=(1, [1]))
@example(case=(MAX_TARGET, [1]))
@example(case=(MAX_VALUE, [MAX_VALUE]))
@example(case=(MAX_VALUE + 1, [MAX_VALUE]))
@example(case=(1, [1] * MAX_SIZE))
@example(case=(MAX_SIZE, [1] * MAX_SIZE))
@example(case=(MAX_SIZE + 1, [1] * MAX_SIZE))
@example(case=(MAX_TARGET, [MAX_VALUE] * MAX_SIZE))
@example(case=(MAX_TARGET - MAX_VALUE, [MAX_VALUE] * MAX_SIZE))
@example(case=(MAX_VALUE, [MAX_VALUE] + [1] * (MAX_SIZE - 1)))
@example(case=(MAX_VALUE, [1] * (MAX_SIZE - 1) + [MAX_VALUE]))
@example(case=(6, [1, 1, 1, 6]))
@example(case=(6, [6, 1, 1, 1]))
@example(case=(5, [2, 3, 2, 3]))
def test_min_subarray_length_matches_reference(case: tuple[int, list[int]]) -> None:
    target, nums = case
    assert Solution().minSubArrayLen(target, nums.copy()) == reference(target, nums)
