from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.fenwick_tree.problem_327 import Solution

MAX_SIZE = 10**5
MIN_VALUE, MAX_VALUE = -(2**31), 2**31 - 1
BOUND = 10**5
MAX_ANSWER = 2**31 - 1
MAX_ZERO_RUN = 65535


def reference(nums: list[int], lower: int, upper: int) -> int:
    items = [0]
    for num in nums:
        items.append(items[-1] + num)
    n = len(items)
    buffer = [0] * n
    total, width = 0, 1
    while width < n:
        for start in range(0, n, 2 * width):
            middle, stop = min(start + width, n), min(start + 2 * width, n)
            first = last = middle
            for left in range(start, middle):
                while first < stop and items[first] - items[left] < lower:
                    first += 1
                while last < stop and items[last] - items[left] <= upper:
                    last += 1
                total += last - first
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


@st.composite
def cases(draw: st.DrawFn) -> tuple[list[int], int, int]:
    pattern = draw(st.integers(0, 3))
    if pattern == 0:
        # 任意数组最多 65535 项时，全部区间的数量仍在 32 位答案预算内。
        nums = draw(
            st.lists(st.integers(MIN_VALUE, MAX_VALUE), min_size=1, max_size=MAX_ZERO_RUN)
        )
    else:
        n = draw(st.integers(1, MAX_SIZE))
        if pattern == 1:
            # 同号且绝对值至少为 5，每个起点最多计入 20000 个区间。
            positive = draw(st.integers(0, 1))
            magnitude = draw(st.integers(5, MAX_VALUE if positive else -MIN_VALUE))
            nums = [magnitude if positive else -magnitude] * n
        elif pattern == 2:
            zeros = draw(st.integers(0, min(n, MAX_ZERO_RUN)))
            value = draw(st.integers(1, MAX_VALUE))
            return [0] * zeros + [value] * (n - zeros), 0, 0
        else:
            nums = [MIN_VALUE, MAX_VALUE] * (n // 2)
            if n % 2:
                nums.append(MIN_VALUE)
            bound = draw(st.integers(-1, 1))
            return nums, bound, bound
    lower = draw(st.integers(-BOUND, BOUND))
    upper = draw(st.integers(lower, BOUND))
    return nums, lower, upper


# 最大规模用例包含参考模型，不使用默认单例时限。
@settings(max_examples=100, derandomize=True, deadline=None)
@given(case=cases())
@example(case=([-2, 5, -1], -2, 2))
@example(case=([0], 0, 0))
@example(case=([MIN_VALUE], -BOUND, BOUND))
@example(case=([MAX_VALUE], -BOUND, BOUND))
@example(case=([-BOUND], -BOUND, -BOUND))
@example(case=([BOUND], BOUND, BOUND))
@example(case=([1], 0, 0))
@example(case=([0, 0, 0], 0, 0))
@example(case=([1, -1], 0, 0))
@example(case=([-1, 1], 0, 0))
@example(case=([1, 2, 3], 3, 3))
@example(case=([-1, -2, -3], -3, -3))
@example(case=([MIN_VALUE, MAX_VALUE], -1, -1))
@example(case=([MAX_VALUE, MIN_VALUE], -1, -1))
@example(case=([MIN_VALUE, MIN_VALUE, MAX_VALUE, MAX_VALUE], -2, -1))
@example(case=([BOUND, -BOUND, BOUND, -BOUND], 0, 0))
@example(case=([0] * MAX_ZERO_RUN, 0, 0))
@example(case=([0] * MAX_SIZE, 1, 1))
@example(case=([0] * MAX_SIZE, -1, -1))
@example(case=([MIN_VALUE] * MAX_SIZE, -BOUND, BOUND))
@example(case=([MAX_VALUE] * MAX_SIZE, -BOUND, BOUND))
@example(case=([1] * MAX_SIZE, 1, 1))
@example(case=([-1] * MAX_SIZE, -1, -1))
@example(case=([5] * MAX_SIZE, -BOUND, BOUND))
@example(case=([-5] * MAX_SIZE, -BOUND, BOUND))
@example(case=([MIN_VALUE, MAX_VALUE] * (MAX_SIZE // 2), -1, -1))
@example(case=([0] * MAX_ZERO_RUN + [MAX_VALUE] * (MAX_SIZE - MAX_ZERO_RUN), 0, 0))
@example(case=([0] * MAX_ZERO_RUN + [1] + [0] * 255 + [1, 0] * 127, 0, 0))
def test_range_sum_count_matches_merge_model(case: tuple[list[int], int, int]) -> None:
    nums, lower, upper = case
    expected = reference(nums, lower, upper)
    assert 0 <= expected <= MAX_ANSWER
    assert Solution().countRangeSum(nums.copy(), lower, upper) == expected


@settings(max_examples=100, derandomize=True)
@given(
    nums=st.lists(st.integers(MIN_VALUE, MAX_VALUE), min_size=1, max_size=16),
    lower=st.integers(-BOUND, BOUND),
    upper=st.integers(-BOUND, BOUND),
)
@example(nums=[-2, 5, -1], lower=-2, upper=2)
@example(nums=[0], lower=0, upper=0)
@example(nums=[0, 0, 0], lower=0, upper=0)
@example(nums=[1, -1], lower=0, upper=0)
@example(nums=[1, 2, 3], lower=3, upper=3)
@example(nums=[-1, -2, -3], lower=-3, upper=-3)
@example(nums=[-BOUND, BOUND], lower=-BOUND, upper=BOUND)
@example(nums=[MIN_VALUE, MAX_VALUE], lower=-1, upper=-1)
@example(nums=[MAX_VALUE, MIN_VALUE], lower=-1, upper=-1)
@example(nums=[MIN_VALUE, MIN_VALUE, MAX_VALUE, MAX_VALUE], lower=-2, upper=-1)
def test_reference_matches_direct_interval_count(nums: list[int], lower: int, upper: int) -> None:
    if lower > upper:
        lower, upper = upper, lower
    expected = 0
    for start in range(len(nums)):
        total = 0
        for stop in range(start, len(nums)):
            total += nums[stop]
            expected += lower <= total <= upper
    assert reference(nums, lower, upper) == expected
