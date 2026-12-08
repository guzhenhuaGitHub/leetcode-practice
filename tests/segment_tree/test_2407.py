from math import isqrt

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.segment_tree.problem_2407 import Solution

LIMIT = 10**5


def reference(nums: list[int], k: int) -> int:
    # 值域分块维护独立动态规划模型，避免最大长度边界下枚举所有前驱。
    block_size = isqrt(LIMIT) + 1
    best = [0] * (LIMIT + 1)
    blocks = [0] * ((LIMIT + 1 + block_size - 1) // block_size)
    answer = 0
    for value in nums:
        left, right = max(1, value - k), value
        previous = 0
        while left < right and left % block_size:
            previous = max(previous, best[left])
            left += 1
        while left + block_size <= right:
            previous = max(previous, blocks[left // block_size])
            left += block_size
        while left < right:
            previous = max(previous, best[left])
            left += 1
        current = previous + 1
        best[value] = max(best[value], current)
        index = value // block_size
        blocks[index] = max(blocks[index], current)
        answer = max(answer, current)
    return answer


@settings(max_examples=100, derandomize=True, deadline=None)
@given(
    nums=st.lists(st.integers(1, LIMIT), min_size=1, max_size=LIMIT),
    k=st.integers(1, LIMIT),
)
@example(nums=[4, 2, 1, 4, 3, 4, 5, 8, 15], k=3)
@example(nums=[7, 4, 5, 1, 8, 12, 4, 7], k=5)
@example(nums=[1, 5], k=1)
@example(nums=[1], k=1)
@example(nums=[LIMIT], k=LIMIT)
@example(nums=[1] * LIMIT, k=LIMIT)
@example(nums=list(range(1, LIMIT + 1)), k=1)
@example(nums=[5, 4, 3, 2, 1], k=LIMIT)
@example(nums=[1, 3], k=2)
@example(nums=[1, 4], k=2)
@example(nums=[1, 4, 2, 3, 5], k=2)
@example(nums=[1, 2, 2, 3], k=1)
@example(nums=[316, 317, 633, 634, 950, 951], k=317)
def test_length_of_lis_matches_reference(nums: list[int], k: int) -> None:
    expected = reference(nums, k)
    assert Solution().lengthOfLIS(nums.copy(), k) == expected
