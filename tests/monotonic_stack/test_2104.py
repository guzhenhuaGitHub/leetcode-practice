from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.monotonic_stack.problem_2104 import Solution

LIMIT = 10**9
MAX_SIZE = 1000


def reference(nums: list[int]) -> int:
    total = 0
    for start, value in enumerate(nums):
        smallest = largest = value
        for end in range(start + 1, len(nums)):
            value = nums[end]
            if value < smallest:
                smallest = value
            if value > largest:
                largest = value
            total += largest - smallest
    return total


@settings(max_examples=100, derandomize=True, deadline=None)
@given(nums=st.lists(st.integers(-LIMIT, LIMIT), min_size=1, max_size=MAX_SIZE))
@example(nums=[1, 2, 3])
@example(nums=[1, 3, 3])
@example(nums=[4, -2, -3, 4, 1])
@example(nums=[-LIMIT])
@example(nums=[LIMIT])
@example(nums=[0])
@example(nums=[-LIMIT, LIMIT])
@example(nums=[LIMIT, -LIMIT])
@example(nums=[-LIMIT] * MAX_SIZE)
@example(nums=[LIMIT] * MAX_SIZE)
@example(nums=[0] * MAX_SIZE)
@example(nums=[-LIMIT, LIMIT] * (MAX_SIZE // 2))
@example(nums=[-LIMIT + 2 * LIMIT * i // (MAX_SIZE - 1) for i in range(MAX_SIZE)])
@example(nums=[LIMIT - 2 * LIMIT * i // (MAX_SIZE - 1) for i in range(MAX_SIZE)])
@example(nums=[2, 1, 1, 2])
@example(nums=[1, 3, 3, 1])
@example(nums=[-3, -1, -2])
@example(nums=[-1, 0, -1, 0, 1])
def test_subarray_ranges_matches_reference(nums: list[int]) -> None:
    expected = reference(nums)
    actual = Solution().subArrayRanges(nums.copy())
    assert actual == expected
