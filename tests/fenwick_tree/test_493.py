from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.fenwick_tree.problem_493 import Solution

MAX_SIZE = 50000
MIN_VALUE, MAX_VALUE = -(2**31), 2**31 - 1


def reference(nums: list[int]) -> int:
    n = len(nums)
    items = nums.copy()
    buffer = [0] * n
    total, width = 0, 1
    while width < n:
        for start in range(0, n, 2 * width):
            middle, stop = min(start + width, n), min(start + 2 * width, n)
            right = middle
            for left in range(start, middle):
                while right < stop and items[left] > 2 * items[right]:
                    right += 1
                total += right - middle
            left, right = start, middle
            for position in range(start, stop):
                if right == stop or (left < middle and items[left] <= items[right]):
                    buffer[position] = items[left]
                    left += 1
                else:
                    buffer[position] = items[right]
                    right += 1
        items, buffer = buffer, items
        width *= 2
    return total


# 长度下限按官方补充约束核对：https://leetcode.com/problems/reverse-pairs/
# 最大规模用例包含参考模型，不使用默认单例时限。
@settings(max_examples=100, derandomize=True, deadline=None)
@given(nums=st.lists(st.integers(MIN_VALUE, MAX_VALUE), min_size=1, max_size=MAX_SIZE))
@example(nums=[1, 3, 2, 3, 1])
@example(nums=[2, 4, 3, 5, 1])
@example(nums=[MIN_VALUE])
@example(nums=[MAX_VALUE])
@example(nums=[0])
@example(nums=[0, 0])
@example(nums=[-1, -1])
@example(nums=[1, 1])
@example(nums=[2, 1])
@example(nums=[3, 1])
@example(nums=[1, 2])
@example(nums=[-2, -1])
@example(nums=[-3, -1])
@example(nums=[-1, -2])
@example(nums=[MIN_VALUE, MIN_VALUE])
@example(nums=[MAX_VALUE, MAX_VALUE])
@example(nums=[MAX_VALUE, MIN_VALUE])
@example(nums=[MIN_VALUE, MAX_VALUE])
@example(nums=[MAX_VALUE, 2**30])
@example(nums=[MAX_VALUE, 2**30 - 1])
@example(nums=[MIN_VALUE, -(2**30)])
@example(nums=[MIN_VALUE, -(2**30) - 1])
@example(nums=[0, -1, 0, -1])
@example(nums=[MIN_VALUE, 0, MAX_VALUE, MIN_VALUE, 0, MAX_VALUE])
@example(nums=[MIN_VALUE] * MAX_SIZE)
@example(nums=[MAX_VALUE] * MAX_SIZE)
@example(nums=[0] * MAX_SIZE)
@example(nums=list(range(1, MAX_SIZE + 1)))
@example(nums=list(range(MAX_SIZE, 0, -1)))
@example(nums=list(range(-MAX_SIZE, 0)))
@example(nums=list(range(-1, -MAX_SIZE - 1, -1)))
@example(nums=[MIN_VALUE, MAX_VALUE] * (MAX_SIZE // 2))
@example(nums=[MAX_VALUE, MIN_VALUE] * (MAX_SIZE // 2))
@example(nums=[MAX_VALUE] + [MIN_VALUE] * (MAX_SIZE - 1))
@example(nums=[MIN_VALUE] + [MAX_VALUE] * (MAX_SIZE - 1))
@example(nums=[1, 2] * (MAX_SIZE // 2))
@example(nums=[1, 3] * (MAX_SIZE // 2))
def test_reverse_pair_count_matches_merge_model(nums: list[int]) -> None:
    expected = reference(nums)
    actual = Solution().reversePairs(nums.copy())
    assert actual == expected


@settings(max_examples=100, derandomize=True)
@given(nums=st.lists(st.integers(MIN_VALUE, MAX_VALUE), min_size=1, max_size=16))
@example(nums=[1, 3, 2, 3, 1])
@example(nums=[2, 4, 3, 5, 1])
@example(nums=[2, 1])
@example(nums=[3, 1])
@example(nums=[-2, -1])
@example(nums=[-1, -1])
@example(nums=[MAX_VALUE, 2**30])
@example(nums=[MAX_VALUE, 2**30 - 1])
@example(nums=[MIN_VALUE, -(2**30)])
@example(nums=[MIN_VALUE, -(2**30) - 1])
def test_reference_matches_direct_pair_count(nums: list[int]) -> None:
    expected = sum(
        nums[i] > 2 * nums[j] for i in range(len(nums)) for j in range(i + 1, len(nums))
    )
    assert reference(nums) == expected
