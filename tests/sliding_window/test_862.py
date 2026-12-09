from heapq import heappop, heappush

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.sliding_window.problem_862 import Solution

MAX_SIZE = 10**5
MIN_VALUE, MAX_VALUE = -(10**5), 10**5
MAX_K = 10**9


def reference(nums: list[int], k: int) -> int:
    prefixes = [(0, 0)]
    total = 0
    best = len(nums) + 1
    for right, value in enumerate(nums, 1):
        total += value
        while prefixes and total - prefixes[0][0] >= k:
            _, left = heappop(prefixes)
            best = min(best, right - left)
        heappush(prefixes, (total, right))
    return best if best <= len(nums) else -1


@st.composite
def cases(draw: st.DrawFn) -> tuple[list[int], int]:
    values = st.one_of(st.integers(MIN_VALUE, MAX_VALUE), st.sampled_from([-1, 0, 1]))
    nums = draw(st.lists(values, min_size=1, max_size=MAX_SIZE))
    k = draw(st.one_of(st.integers(1, MAX_K), st.sampled_from([1, MAX_VALUE, MAX_K])))
    left = draw(st.integers(0, len(nums) - 1))
    right = draw(st.integers(left + 1, len(nums)))
    subtotal = sum(nums[left:right])
    if 1 <= subtotal <= MAX_K:
        k = draw(st.sampled_from([k, subtotal, min(MAX_K, subtotal + 1)]))
    return nums, k


@settings(max_examples=100, derandomize=True, deadline=None)
@given(case=cases())
@example(case=([1], 1))
@example(case=([1, 2], 4))
@example(case=([2, -1, 2], 3))
@example(case=([MIN_VALUE], 1))
@example(case=([MAX_VALUE], MAX_VALUE))
@example(case=([MAX_VALUE], MAX_K))
@example(case=([0], 1))
@example(case=([1, -1, 3], 3))
@example(case=([84, -37, 32, 40, 95], 167))
@example(case=([2, -2, 2, -2, 3], 3))
@example(case=([-10, 2, 3], 5))
@example(case=([1, 2, 3], 3))
@example(case=([MIN_VALUE] * MAX_SIZE, 1))
@example(case=([MAX_VALUE] * MAX_SIZE, MAX_K))
@example(case=([0] * (MAX_SIZE - 1) + [1], 1))
@example(case=([1] * MAX_SIZE, MAX_SIZE))
@example(case=([1] * MAX_SIZE, MAX_SIZE + 1))
@example(case=([MIN_VALUE, MAX_VALUE] * (MAX_SIZE // 2), MAX_VALUE))
def test_shortest_subarray_matches_reference(case: tuple[list[int], int]) -> None:
    nums, k = case
    assert Solution().shortestSubarray(nums, k) == reference(nums, k)
