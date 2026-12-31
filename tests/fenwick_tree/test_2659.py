from collections import deque

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.fenwick_tree.problem_2659 import Solution

MAX_SIZE = 10**5
MIN_VALUE, MAX_VALUE = -(10**9), 10**9


def reference(nums: list[int]) -> int:
    order = sorted(range(len(nums)), key=nums.__getitem__)
    operations = len(nums)
    for removed in range(1, len(order)):
        if order[removed] < order[removed - 1]:
            operations += len(nums) - removed
    return operations


# 最大规模用例包含参考模型，不以默认单例时限衡量实现性能。
@settings(max_examples=100, derandomize=True, deadline=None)
@given(
    nums=st.lists(
        st.integers(MIN_VALUE, MAX_VALUE),
        min_size=1,
        max_size=MAX_SIZE,
        unique=True,
    )
)
@example(nums=[3, 4, -1])
@example(nums=[1, 2, 4, 3])
@example(nums=[1, 2, 3])
@example(nums=[MIN_VALUE])
@example(nums=[MAX_VALUE])
@example(nums=[0])
@example(nums=[MIN_VALUE, MAX_VALUE])
@example(nums=[MAX_VALUE, MIN_VALUE])
@example(nums=[2, 0, 3, 1])
@example(nums=[2, 3, 0, 1])
@example(nums=list(range(MAX_SIZE)))
@example(nums=list(range(MAX_SIZE - 1, -1, -1)))
@example(nums=[MAX_SIZE - 1] + list(range(MAX_SIZE - 1)))
@example(nums=list(range(1, MAX_SIZE)) + [0])
@example(nums=[MIN_VALUE] + list(range(MAX_SIZE - 2)) + [MAX_VALUE])
def test_operation_count_matches_circular_order(nums: list[int]) -> None:
    expected = reference(nums)
    assert Solution().countOperationsToEmptyArray(nums.copy()) == expected


@settings(max_examples=100, derandomize=True)
@given(
    nums=st.lists(
        st.integers(MIN_VALUE, MAX_VALUE), min_size=1, max_size=12, unique=True
    )
)
@example(nums=[3, 4, -1])
@example(nums=[1, 2, 4, 3])
@example(nums=[1, 2, 3])
@example(nums=[MIN_VALUE])
@example(nums=[MAX_VALUE, MIN_VALUE])
@example(nums=[2, 0, 3, 1])
@example(nums=[2, 3, 0, 1])
def test_reference_matches_direct_simulation(nums: list[int]) -> None:
    pending = deque(nums)
    expected = 0
    while pending:
        smallest = min(pending)
        value = pending.popleft()
        if value != smallest:
            pending.append(value)
        expected += 1
    assert reference(nums) == expected
