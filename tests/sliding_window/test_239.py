from heapq import heappop, heappush

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.sliding_window.problem_239 import Solution

MAX_SIZE = 10**5
MIN_VALUE, MAX_VALUE = -(10**4), 10**4


def reference(nums: list[int], k: int) -> list[int]:
    heap: list[tuple[int, int]] = []
    result: list[int] = []
    for right, value in enumerate(nums):
        heappush(heap, (-value, right))
        if right < k - 1:
            continue
        while heap[0][1] <= right - k:
            heappop(heap)
        result.append(-heap[0][0])
    return result


@st.composite
def cases(draw: st.DrawFn) -> tuple[list[int], int]:
    values = st.one_of(st.integers(MIN_VALUE, MAX_VALUE), st.sampled_from([-1, 0, 1]))
    nums = draw(st.lists(values, min_size=1, max_size=MAX_SIZE))
    mode = draw(st.sampled_from(["arbitrary", "increasing", "decreasing", "constant"]))
    if mode in ("increasing", "decreasing"):
        nums.sort(reverse=mode == "decreasing")
    elif mode == "constant":
        nums = [nums[0]] * len(nums)
    k = draw(st.integers(1, len(nums)))
    return nums, k


@settings(max_examples=100, derandomize=True, deadline=None)
@given(case=cases())
@example(case=([1, 3, -1, -3, 5, 3, 6, 7], 3))
@example(case=([1], 1))
@example(case=([MIN_VALUE], 1))
@example(case=([MAX_VALUE], 1))
@example(case=([1, 2, 3, 4, 5], 3))
@example(case=([5, 4, 3, 2, 1], 3))
@example(case=([-5, -2, -3, -4], 2))
@example(case=([5, 5, 1, 1], 2))
@example(case=([5, 1, 5, 1, 1], 3))
@example(case=([9, 1, 2, 3], 2))
@example(case=([1, 3, 3, 2, 5, 5, 1], 3))
@example(case=([MIN_VALUE, MAX_VALUE, MIN_VALUE, MAX_VALUE], 2))
@example(case=([MIN_VALUE, MAX_VALUE] * (MAX_SIZE // 2), 1))
@example(case=([MIN_VALUE] * MAX_SIZE, MAX_SIZE))
@example(case=([MAX_VALUE] * MAX_SIZE, MAX_SIZE))
@example(case=([MAX_VALUE] + [MIN_VALUE] * (MAX_SIZE - 1), 2))
@example(case=([MIN_VALUE] * (MAX_SIZE - 1) + [MAX_VALUE], MAX_SIZE - 1))
def test_window_maxima_match_reference(case: tuple[list[int], int]) -> None:
    nums, k = case
    expected = reference(nums, k)
    assert Solution().maxSlidingWindow(nums, k) == expected
