from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.fenwick_tree.problem_2179 import Solution

MAX_SIZE = 10**5


def reference(nums1: list[int], nums2: list[int]) -> int:
    positions = [0] * len(nums2)
    for index, value in enumerate(nums2):
        positions[value] = index
    items = [(positions[value], index) for index, value in enumerate(nums1)]
    n = len(items)
    buffer = [(0, 0)] * n
    left_counts, right_counts = [0] * n, [0] * n
    width = 1
    while width < n:
        for start in range(0, n, 2 * width):
            middle, stop = min(start + width, n), min(start + 2 * width, n)
            left, right = start, middle
            for target in range(start, stop):
                if right == stop or (left < middle and items[left][0] < items[right][0]):
                    value, index = items[left]
                    right_counts[index] += stop - right
                    buffer[target] = value, index
                    left += 1
                else:
                    value, index = items[right]
                    left_counts[index] += left - start
                    buffer[target] = value, index
                    right += 1
        items, buffer = buffer, items
        width *= 2
    return sum(a * b for a, b in zip(left_counts, right_counts, strict=True))


@st.composite
def cases(draw: st.DrawFn, max_size: int) -> tuple[list[int], list[int]]:
    n = draw(st.integers(3, max_size))
    pattern = draw(st.integers(0, 3))
    ordered = list(range(n))
    if pattern == 0:
        return draw(st.permutations(ordered)), draw(st.permutations(ordered))
    if pattern == 1:
        return ordered, ordered.copy()
    if pattern == 2:
        return ordered, list(reversed(ordered))
    cut = draw(st.integers(0, n - 1))
    return ordered, ordered[cut:] + ordered[:cut]


# 最大规模用例包含参考模型，不使用默认单例时限。
@settings(max_examples=100, derandomize=True, deadline=None)
@given(case=cases(MAX_SIZE))
@example(case=([2, 0, 1, 3], [0, 1, 2, 3]))
@example(case=([4, 0, 1, 3, 2], [4, 1, 0, 2, 3]))
@example(case=([0, 1, 2], [0, 1, 2]))
@example(case=([0, 1, 2], [2, 1, 0]))
@example(case=([2, 1, 0], [2, 1, 0]))
@example(case=([0, 1, 2], [0, 2, 1]))
@example(case=([0, 1, 2, 3], [1, 0, 3, 2]))
@example(case=([0, 1, 2, 3], [3, 0, 1, 2]))
@example(case=(list(range(MAX_SIZE)), list(range(MAX_SIZE))))
@example(case=(list(range(MAX_SIZE)), list(range(MAX_SIZE - 1, -1, -1))))
@example(case=(list(range(MAX_SIZE - 1, -1, -1)), list(range(MAX_SIZE - 1, -1, -1))))
@example(case=(list(range(MAX_SIZE)), list(range(1, MAX_SIZE)) + [0]))
@example(case=(list(range(MAX_SIZE)), [MAX_SIZE - 1] + list(range(MAX_SIZE - 1))))
@example(
    case=(
        list(range(MAX_SIZE)),
        list(range(MAX_SIZE // 2, MAX_SIZE)) + list(range(MAX_SIZE // 2)),
    )
)
def test_good_triplets_match_merge_counts(case: tuple[list[int], list[int]]) -> None:
    nums1, nums2 = case
    expected = reference(nums1, nums2)
    assert Solution().goodTriplets(nums1.copy(), nums2.copy()) == expected


@settings(max_examples=100, derandomize=True)
@given(case=cases(10))
@example(case=([2, 0, 1, 3], [0, 1, 2, 3]))
@example(case=([4, 0, 1, 3, 2], [4, 1, 0, 2, 3]))
@example(case=([0, 1, 2], [0, 1, 2]))
@example(case=([0, 1, 2], [2, 1, 0]))
@example(case=([0, 1, 2, 3], [1, 0, 3, 2]))
def test_reference_matches_direct_triplets(case: tuple[list[int], list[int]]) -> None:
    nums1, nums2 = case
    positions = {value: index for index, value in enumerate(nums2)}
    expected = sum(
        positions[nums1[i]] < positions[nums1[j]] < positions[nums1[k]]
        for i in range(len(nums1))
        for j in range(i + 1, len(nums1))
        for k in range(j + 1, len(nums1))
    )
    assert reference(nums1, nums2) == expected
