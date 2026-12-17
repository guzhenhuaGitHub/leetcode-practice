from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.backtracking.problem_698 import Solution


def reference(nums: list[int], k: int) -> bool:
    total = sum(nums)
    if total % k:
        return False
    target = total // k
    remainders = [-1] * (1 << len(nums))
    remainders[0] = 0
    for mask, remainder in enumerate(remainders):
        if remainder < 0:
            continue
        for index, value in enumerate(nums):
            bit = 1 << index
            if not mask & bit and remainder + value <= target:
                remainders[mask | bit] = (remainder + value) % target
    return remainders[-1] == 0


@st.composite
def cases(draw: st.DrawFn) -> tuple[list[int], int]:
    size = draw(st.integers(1, 16))
    distinct = draw(st.integers((size + 3) // 4, size))
    values = draw(
        st.lists(st.integers(1, 9999), min_size=distinct, max_size=distinct, unique=True)
    )
    nums: list[int] = []
    remaining = size
    for index, value in enumerate(values):
        slots = distinct - index - 1
        count = draw(st.integers(max(1, remaining - 4 * slots), min(4, remaining - slots)))
        nums.extend([value] * count)
        remaining -= count
    nums = list(draw(st.permutations(nums)))
    return nums, draw(st.integers(1, size))


@settings(max_examples=100, derandomize=True)
@given(case=cases())
@example(case=([4, 3, 2, 3, 5, 2, 1], 4))
@example(case=([1, 2, 3, 4], 3))
@example(case=([1], 1))
@example(case=([9999], 1))
@example(case=([1, 1, 1, 1], 4))
@example(case=([9999] * 4, 4))
@example(case=([1, 2, 3, 4] * 4, 1))
@example(case=([1, 2, 3, 4] * 4, 16))
@example(case=([1, 2, 3, 4] * 4, 8))
@example(case=([9996, 9997, 9998, 9999] * 4, 8))
@example(case=([2, 2, 2, 2, 3, 4, 5], 4))
@example(case=([1, 1, 1, 9], 3))
def test_partition_matches_subset_model(case: tuple[list[int], int]) -> None:
    nums, k = case
    assert Solution().canPartitionKSubsets(nums.copy(), k) == reference(nums, k)
