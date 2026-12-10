from itertools import accumulate

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.binary_search.problem_410 import Solution

MAX_SIZE = 1000
MAX_VALUE = 10**6


def reference(nums: list[int], k: int) -> int:
    prefixes = list(accumulate(nums, initial=0))
    previous = prefixes.copy()
    for groups in range(2, k + 1):
        current = [0] * (len(nums) + 1)
        cut = groups - 1
        for end in range(groups, len(nums) + 1):
            # 前段最优值不减，末段和不增；交点两侧包含最优切分。
            while cut + 1 < end and previous[cut] < prefixes[end] - prefixes[cut]:
                cut += 1
            best = max(previous[cut], prefixes[end] - prefixes[cut])
            if cut > groups - 1:
                best = min(best, max(previous[cut - 1], prefixes[end] - prefixes[cut - 1]))
            current[end] = best
        previous = current
    return previous[-1]


@st.composite
def cases(draw: st.DrawFn) -> tuple[list[int], int]:
    nums = draw(st.lists(st.integers(0, MAX_VALUE), min_size=1, max_size=MAX_SIZE))
    mode = draw(st.sampled_from(["arbitrary", "increasing", "decreasing", "constant"]))
    if mode in ("increasing", "decreasing"):
        nums.sort(reverse=mode == "decreasing")
    elif mode == "constant":
        nums = [nums[0]] * len(nums)
    k = draw(st.integers(1, min(50, len(nums))))
    return nums, k


@settings(max_examples=100, derandomize=True, deadline=None)
@given(case=cases())
@example(case=([7, 2, 5, 10, 8], 2))
@example(case=([1, 2, 3, 4, 5], 2))
@example(case=([1, 4, 4], 3))
@example(case=([0], 1))
@example(case=([MAX_VALUE], 1))
@example(case=([0, 0, 0], 2))
@example(case=([0, MAX_VALUE, 0, 0], 3))
@example(case=([1, 1, 1], 2))
@example(case=([10, 1, 1, 1, 10], 2))
@example(case=([0] * MAX_SIZE, 1))
@example(case=([0] * MAX_SIZE, 50))
@example(case=([MAX_VALUE] * MAX_SIZE, 1))
@example(case=([MAX_VALUE] * MAX_SIZE, 50))
@example(case=([MAX_VALUE] * 50, 50))
@example(case=([0, MAX_VALUE] * (MAX_SIZE // 2), 49))
def test_minimum_largest_sum_matches_reference(case: tuple[list[int], int]) -> None:
    nums, k = case
    assert Solution().splitArray(nums, k) == reference(nums, k)
