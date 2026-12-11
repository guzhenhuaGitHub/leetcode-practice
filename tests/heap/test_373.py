from bisect import bisect_left, bisect_right
from collections import Counter

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.heap.problem_373 import Solution

MAX_SIZE = 10**5
MAX_K = 10**4
MIN_VALUE, MAX_VALUE = -(10**9), 10**9


def reference_sums(nums1: list[int], nums2: list[int], k: int) -> list[int]:
    # 前 k 个元素足以确定最小 k 个和，包含重复值的重数。
    a, b = nums1[:k], nums2[:k]
    low, high = a[0] + b[0], a[-1] + b[-1]
    while low < high:
        middle = (low + high) // 2
        count = sum(bisect_right(b, middle - value) for value in a)
        if count >= k:
            high = middle
        else:
            low = middle + 1
    smaller = [
        value + b[j]
        for value in a
        for j in range(bisect_left(b, low - value))
    ]
    return sorted(smaller) + [low] * (k - len(smaller))


@st.composite
def cases(draw: st.DrawFn) -> tuple[list[int], list[int], int]:
    values = st.integers(MIN_VALUE, MAX_VALUE)
    nums1 = sorted(draw(st.lists(values, min_size=1, max_size=MAX_SIZE)))
    nums2 = sorted(draw(st.lists(values, min_size=1, max_size=MAX_SIZE)))
    k = draw(st.integers(1, min(MAX_K, len(nums1) * len(nums2))))
    return nums1, nums2, k


@settings(max_examples=100, derandomize=True)
@given(case=cases())
@example(case=([1, 7, 11], [2, 4, 6], 3))
@example(case=([1, 1, 2], [1, 2, 3], 2))
@example(case=([MIN_VALUE], [MIN_VALUE], 1))
@example(case=([MAX_VALUE], [MAX_VALUE], 1))
@example(case=([-2, 0, 2], [-2, 0, 2], 9))
@example(case=([0, 1], [0, 1], 2))
@example(case=([0], [0] * MAX_SIZE, MAX_K))
@example(case=([0] * MAX_SIZE, [0], MAX_K))
@example(case=([MIN_VALUE] * MAX_SIZE, [MAX_VALUE] * MAX_SIZE, MAX_K))
@example(case=(list(range(MAX_SIZE)), list(range(MAX_SIZE)), MAX_K))
def test_smallest_pairs_match_reference(
    case: tuple[list[int], list[int], int],
) -> None:
    nums1, nums2, k = case
    expected = reference_sums(nums1, nums2, k)
    result = Solution().kSmallestPairs(nums1.copy(), nums2.copy(), k)
    assert len(result) == k
    assert all(len(pair) == 2 for pair in result)
    counts1, counts2 = Counter(nums1), Counter(nums2)
    for (u, v), count in Counter(map(tuple, result)).items():
        assert count <= counts1[u] * counts2[v]
    assert sorted(u + v for u, v in result) == expected
