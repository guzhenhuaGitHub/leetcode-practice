from bisect import bisect_left

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.dynamic_programming.problem_673 import Solution

MIN_VALUE, MAX_VALUE = -(10**6), 10**6
MAX_SIZE = 2000


def reference(nums: list[int]) -> int:
    # 按结尾值聚合最佳长度和计数；相同值不互相延伸。
    values = sorted(set(nums))
    lengths = [0] * (len(values) + 1)
    counts = [0] * (len(values) + 1)
    for num in nums:
        rank = bisect_left(values, num) + 1
        index = rank - 1
        best, count = 0, 0
        while index:
            if lengths[index] > best:
                best, count = lengths[index], counts[index]
            elif lengths[index] == best:
                count += counts[index]
            index -= index & -index
        length, count = best + 1, count if best else 1
        index = rank
        while index < len(lengths):
            if length > lengths[index]:
                lengths[index], counts[index] = length, count
            elif length == lengths[index]:
                counts[index] += count
            index += index & -index
    index = len(values)
    best, count = 0, 0
    while index:
        if lengths[index] > best:
            best, count = lengths[index], counts[index]
        elif lengths[index] == best:
            count += counts[index]
        index -= index & -index
    return count


@settings(max_examples=100, derandomize=True)
@given(nums=st.lists(st.integers(MIN_VALUE, MAX_VALUE), min_size=1, max_size=MAX_SIZE))
@example(nums=[1, 3, 5, 4, 7])
@example(nums=[1, 1, 1, 2, 2, 2, 3, 3, 3])
@example(nums=[2, 2, 2, 2, 2])
@example(nums=[MIN_VALUE])
@example(nums=[MAX_VALUE])
@example(nums=[MIN_VALUE, MAX_VALUE])
@example(nums=[MAX_VALUE, MIN_VALUE])
@example(nums=[0] * MAX_SIZE)
@example(nums=list(range(MAX_SIZE)))
@example(nums=list(range(MAX_SIZE, 0, -1)))
@example(nums=[MIN_VALUE, MAX_VALUE] * (MAX_SIZE // 2))
@example(nums=[1, 2, 1, 2, 3])
@example(nums=[value for value in range(MAX_SIZE // 2) for _ in range(2)])
def test_lis_count_matches_reference(nums: list[int]) -> None:
    assert Solution().findNumberOfLIS(nums.copy()) == reference(nums)
