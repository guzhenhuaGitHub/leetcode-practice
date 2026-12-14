from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.greedy.problem_376 import Solution

MAX_SIZE = 1000
MAX_VALUE = 1000


def reference_length(nums: list[int]) -> int:
    rising = [1] * len(nums)
    falling = [1] * len(nums)
    for i, value in enumerate(nums):
        for j in range(i):
            if nums[j] < value:
                rising[i] = max(rising[i], falling[j] + 1)
            elif nums[j] > value:
                falling[i] = max(falling[i], rising[j] + 1)
    return max(max(rising), max(falling))


@settings(max_examples=100, derandomize=True)
@given(nums=st.lists(st.integers(0, MAX_VALUE), min_size=1, max_size=MAX_SIZE))
@example(nums=[1, 7, 4, 9, 2, 5])
@example(nums=[1, 17, 5, 10, 13, 15, 10, 5, 16, 8])
@example(nums=[1, 2, 3, 4, 5, 6, 7, 8, 9])
@example(nums=[0])
@example(nums=[MAX_VALUE])
@example(nums=[0, MAX_VALUE])
@example(nums=[MAX_VALUE, 0])
@example(nums=[0, 0])
@example(nums=[0, 0, MAX_VALUE, MAX_VALUE, 0, 0])
@example(nums=[1, 2, 3, 2, 1, 2, 3])
@example(nums=[0] * MAX_SIZE)
@example(nums=[MAX_VALUE] * MAX_SIZE)
@example(nums=list(range(MAX_SIZE)))
@example(nums=list(range(MAX_SIZE - 1, -1, -1)))
@example(nums=[0, MAX_VALUE] * (MAX_SIZE // 2))
def test_wiggle_length_matches_subsequence_model(nums: list[int]) -> None:
    assert Solution().wiggleMaxLength(nums.copy()) == reference_length(nums)
