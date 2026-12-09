from math import isqrt

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.monotonic_stack.problem_1856 import Solution

MOD = 10**9 + 7
MAX_SIZE = 10**5
MAX_VALUE = 10**7
INT64_MAX = 2**63 - 1


def reference(nums: list[int]) -> int:
    parent = list(range(len(nums)))
    totals = nums.copy()
    active = [False] * len(nums)

    def root(index: int) -> int:
        while parent[index] != index:
            parent[index] = parent[parent[index]]
            index = parent[index]
        return index

    best = 0
    for index in sorted(range(len(nums)), key=nums.__getitem__, reverse=True):
        active[index] = True
        for neighbor in (index - 1, index + 1):
            if 0 <= neighbor < len(nums) and active[neighbor]:
                other = root(neighbor)
                parent[other] = index
                totals[index] += totals[other]
        best = max(best, nums[index] * totals[index])
    return best % MOD


@st.composite
def arrays(draw: st.DrawFn) -> list[int]:
    size = len(draw(st.lists(st.none(), min_size=1, max_size=MAX_SIZE)))
    nums = [0] * size
    pending = [(0, size, 1, size * MAX_VALUE)]
    while pending:
        start, end, lower, budget = pending.pop()
        length = end - start
        upper = min(MAX_VALUE, isqrt(INT64_MAX // length), budget // length)
        minimum = draw(st.integers(lower, upper))
        pivot = draw(st.integers(start, end - 1))
        nums[pivot] = minimum
        # 每段在最小值处分割；总和预算保证跨越该位置的子数组不溢出。
        remaining = min(budget, INT64_MAX // minimum) - minimum
        left_size, right_size = pivot - start, end - pivot - 1
        if left_size and right_size:
            left_budget = draw(
                st.integers(left_size * minimum, remaining - right_size * minimum)
            )
            pending.append((start, pivot, minimum, left_budget))
            pending.append((pivot + 1, end, minimum, remaining - left_budget))
        elif left_size:
            pending.append((start, pivot, minimum, remaining))
        elif right_size:
            pending.append((pivot + 1, end, minimum, remaining))
    return nums


@settings(max_examples=100, derandomize=True, deadline=None)
@given(nums=arrays())
@example(nums=[1, 2, 3, 2])
@example(nums=[2, 3, 3, 1, 2])
@example(nums=[3, 1, 5, 6, 4, 2])
@example(nums=[1])
@example(nums=[MAX_VALUE])
@example(nums=[1] * MAX_SIZE)
@example(nums=[isqrt(INT64_MAX // MAX_SIZE)] * MAX_SIZE)
@example(nums=[MAX_VALUE] * (INT64_MAX // MAX_VALUE**2))
@example(nums=[MAX_VALUE, 1] * (MAX_SIZE // 2))
@example(nums=[MAX_VALUE] + [1] * (MAX_SIZE - 1))
@example(nums=[1] * (MAX_SIZE - 1) + [MAX_VALUE])
@example(nums=list(range(1, MAX_SIZE + 1)))
@example(nums=list(range(MAX_SIZE, 0, -1)))
@example(nums=[2, 2, 1, 2, 2])
@example(nums=[40000, 1, 30000])
def test_max_sum_min_product_matches_reference(nums: list[int]) -> None:
    assert Solution().maxSumMinProduct(nums.copy()) == reference(nums)
