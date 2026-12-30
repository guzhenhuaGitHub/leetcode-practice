from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.fenwick_tree.problem_2426 import Solution

MAX_SIZE = 10**5
MIN_VALUE, MAX_VALUE = -(10**4), 10**4


def reference(nums1: list[int], nums2: list[int], diff: int) -> int:
    items = [a - b for a, b in zip(nums1, nums2, strict=True)]
    n = len(items)
    buffer = [0] * n
    total, width = 0, 1
    while width < n:
        for start in range(0, n, 2 * width):
            middle, stop = min(start + width, n), min(start + 2 * width, n)
            right = middle
            for left in range(start, middle):
                while right < stop and items[left] > items[right] + diff:
                    right += 1
                total += stop - right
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
def cases(draw: st.DrawFn, max_size: int) -> tuple[list[int], list[int], int]:
    values = st.integers(MIN_VALUE, MAX_VALUE)
    pattern = draw(st.integers(0, 2))
    if pattern == 0:
        nums1 = draw(st.lists(values, min_size=2, max_size=max_size))
        nums2 = draw(st.lists(values, min_size=len(nums1), max_size=len(nums1)))
    else:
        n = draw(st.integers(2, max_size))
        if pattern == 1:
            nums1 = [draw(values)] * n
            nums2 = [draw(values)] * n
        else:
            nums1 = [MIN_VALUE, MAX_VALUE] * (n // 2)
            nums2 = [MAX_VALUE, MIN_VALUE] * (n // 2)
            if n % 2:
                nums1.append(MIN_VALUE)
                nums2.append(MAX_VALUE)
    return nums1, nums2, draw(values)


# 最大规模用例包含参考模型，不使用默认单例时限。
@settings(max_examples=100, derandomize=True, deadline=None)
@given(case=cases(MAX_SIZE))
@example(case=([3, 2, 5], [2, 2, 1], 1))
@example(case=([3, -1], [-2, 2], -1))
@example(case=([0, 0], [0, 0], 0))
@example(case=([0, 0], [0, 0], -1))
@example(case=([1, 0], [0, 0], 1))
@example(case=([1, 0], [0, 0], 0))
@example(case=([0, 1], [0, 0], -1))
@example(case=([0, 1], [0, 0], -2))
@example(case=([MIN_VALUE, 0], [0, 0], MIN_VALUE))
@example(case=([MIN_VALUE + 1, 0], [0, 0], MIN_VALUE))
@example(case=([MAX_VALUE, 0], [0, 0], MAX_VALUE))
@example(case=([MAX_VALUE, -1], [0, 0], MAX_VALUE))
@example(case=([MIN_VALUE, MAX_VALUE], [MAX_VALUE, MIN_VALUE], MIN_VALUE))
@example(case=([MAX_VALUE, MIN_VALUE], [MIN_VALUE, MAX_VALUE], MAX_VALUE))
@example(case=([1, 0, -1], [0, 0, 0], 0))
@example(case=([-1, 0, 1], [0, 0, 0], 0))
@example(case=([0] * MAX_SIZE, [0] * MAX_SIZE, 0))
@example(case=([0] * MAX_SIZE, [0] * MAX_SIZE, -1))
@example(case=([MIN_VALUE] * MAX_SIZE, [MAX_VALUE] * MAX_SIZE, MIN_VALUE))
@example(case=([MAX_VALUE] * MAX_SIZE, [MIN_VALUE] * MAX_SIZE, MAX_VALUE))
@example(case=([MIN_VALUE, MAX_VALUE] * (MAX_SIZE // 2), [0] * MAX_SIZE, MIN_VALUE))
@example(case=([MAX_VALUE, MIN_VALUE] * (MAX_SIZE // 2), [0] * MAX_SIZE, MAX_VALUE))
@example(case=([0] * MAX_SIZE, [MIN_VALUE, MAX_VALUE] * (MAX_SIZE // 2), MIN_VALUE))
@example(case=([0] * MAX_SIZE, [MAX_VALUE, MIN_VALUE] * (MAX_SIZE // 2), MAX_VALUE))
def test_inequality_pair_count_matches_merge_model(case: tuple[list[int], list[int], int]) -> None:
    nums1, nums2, diff = case
    expected = reference(nums1, nums2, diff)
    assert Solution().numberOfPairs(nums1.copy(), nums2.copy(), diff) == expected


@settings(max_examples=100, derandomize=True)
@given(case=cases(16))
@example(case=([3, 2, 5], [2, 2, 1], 1))
@example(case=([3, -1], [-2, 2], -1))
@example(case=([0, 0], [0, 0], 0))
@example(case=([0, 0], [0, 0], -1))
@example(case=([1, 0], [0, 0], 1))
@example(case=([0, 1], [0, 0], -1))
@example(case=([MIN_VALUE, 0], [0, 0], MIN_VALUE))
@example(case=([MAX_VALUE, 0], [0, 0], MAX_VALUE))
@example(case=([MIN_VALUE, MAX_VALUE], [MAX_VALUE, MIN_VALUE], MIN_VALUE))
@example(case=([MAX_VALUE, MIN_VALUE], [MIN_VALUE, MAX_VALUE], MAX_VALUE))
@example(case=([1, 0, -1], [0, 0, 0], 0))
@example(case=([-1, 0, 1], [0, 0, 0], 0))
def test_reference_matches_direct_pair_count(case: tuple[list[int], list[int], int]) -> None:
    nums1, nums2, diff = case
    expected = sum(
        nums1[i] - nums1[j] <= nums2[i] - nums2[j] + diff
        for i in range(len(nums1))
        for j in range(i + 1, len(nums1))
    )
    assert reference(nums1, nums2, diff) == expected
