from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.fenwick_tree.problem_315 import Solution

MAX_SIZE = 10**5
MIN_VALUE, MAX_VALUE = -(10**4), 10**4


def reference(nums: list[int]) -> list[int]:
    n = len(nums)
    counts = [0] * n
    items = list(enumerate(nums))
    buffer = [(0, 0)] * n
    width = 1
    while width < n:
        for start in range(0, n, 2 * width):
            middle, stop = min(start + width, n), min(start + 2 * width, n)
            left, right = start, middle
            for position in range(start, stop):
                if right == stop or (left < middle and items[left][1] <= items[right][1]):
                    counts[items[left][0]] += right - middle
                    buffer[position] = items[left]
                    left += 1
                else:
                    buffer[position] = items[right]
                    right += 1
        items, buffer = buffer, items
        width *= 2
    return counts


# 最大规模用例包含归并参考模型，不以默认单例时限作为题目性能约束。
@settings(max_examples=100, derandomize=True, deadline=None)
@given(nums=st.lists(st.integers(MIN_VALUE, MAX_VALUE), min_size=1, max_size=MAX_SIZE))
@example(nums=[5, 2, 6, 1])
@example(nums=[-1])
@example(nums=[-1, -1])
@example(nums=[MIN_VALUE])
@example(nums=[MAX_VALUE])
@example(nums=[MIN_VALUE, MAX_VALUE])
@example(nums=[MAX_VALUE, MIN_VALUE])
@example(nums=[0, 0, 0, 0])
@example(nums=[2, 2, 1, 1])
@example(nums=[1, 2, 1, 2])
@example(nums=[3, 1, 2, 1])
@example(nums=[-1, -2, 0, -2])
@example(nums=[MIN_VALUE] * MAX_SIZE)
@example(nums=[MAX_VALUE] * MAX_SIZE)
@example(nums=[MIN_VALUE + i * (MAX_VALUE - MIN_VALUE) // (MAX_SIZE - 1) for i in range(MAX_SIZE)])
@example(nums=[MAX_VALUE - i * (MAX_VALUE - MIN_VALUE) // (MAX_SIZE - 1) for i in range(MAX_SIZE)])
@example(nums=[MAX_VALUE] + [MIN_VALUE] * (MAX_SIZE - 1))
@example(nums=[MIN_VALUE] + [MAX_VALUE] * (MAX_SIZE - 1))
@example(nums=[MIN_VALUE, MAX_VALUE] * (MAX_SIZE // 2))
@example(nums=list(range(MAX_VALUE, MIN_VALUE - 1, -1)))
def test_right_smaller_counts_match_merge_model(nums: list[int]) -> None:
    expected = reference(nums)
    actual = Solution().countSmaller(nums.copy())
    assert actual == expected
