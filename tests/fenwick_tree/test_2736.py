from bisect import bisect_left

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.fenwick_tree.problem_2736 import Solution

MAX_SIZE = 10**5
MAX_VALUE = 10**9
Case = tuple[list[int], list[int], list[list[int]]]


def reference(nums1: list[int], nums2: list[int], queries: list[list[int]]) -> list[int]:
    coordinates = sorted(set(nums2))
    size = 1
    while size < len(coordinates):
        size *= 2
    tree = [-1] * (2 * size)
    points = sorted(zip(nums1, nums2, strict=True), reverse=True)
    answers = [-1] * len(queries)
    inserted = 0
    for index in sorted(range(len(queries)), key=lambda i: queries[i][0], reverse=True):
        x, y = queries[index]
        while inserted < len(points) and points[inserted][0] >= x:
            a, b = points[inserted]
            node = size + bisect_left(coordinates, b)
            tree[node] = max(tree[node], a + b)
            node //= 2
            while node:
                tree[node] = max(tree[node * 2], tree[node * 2 + 1])
                node //= 2
            inserted += 1
        left, right = size + bisect_left(coordinates, y), size + len(coordinates)
        best = -1
        while left < right:
            if left % 2:
                best = max(best, tree[left])
                left += 1
            if right % 2:
                right -= 1
                best = max(best, tree[right])
            left //= 2
            right //= 2
        answers[index] = best
    return answers


@st.composite
def cases(draw: st.DrawFn, max_size: int) -> Case:
    value = st.integers(1, MAX_VALUE)
    points = draw(st.lists(st.tuples(value, value), min_size=1, max_size=max_size))
    queries = draw(st.lists(st.tuples(value, value), min_size=1, max_size=max_size))
    return [a for a, _ in points], [b for _, b in points], [[x, y] for x, y in queries]


# 最大规模包含参考模型与生成开销，不用默认单例时限衡量实现。
@settings(max_examples=100, derandomize=True, deadline=None)
@given(case=cases(MAX_SIZE))
@example(case=([4, 3, 1, 2], [2, 4, 9, 5], [[4, 1], [1, 3], [2, 5]]))
@example(case=([3, 2, 5], [2, 3, 4], [[4, 4], [3, 2], [1, 1]]))
@example(case=([2, 1], [2, 3], [[3, 3]]))
@example(case=([1], [1], [[1, 1], [2, 1], [1, 2]]))
@example(case=([MAX_VALUE], [MAX_VALUE], [[MAX_VALUE, MAX_VALUE], [1, 1]]))
@example(case=([1, MAX_VALUE], [MAX_VALUE, 1], [[MAX_VALUE, MAX_VALUE], [1, 1]]))
@example(case=([2, 2, 3], [3, 3, 2], [[2, 3], [3, 2], [3, 3], [2, 3]]))
@example(case=([1] * MAX_SIZE, [1] * MAX_SIZE, [[1, 1]]))
@example(case=([MAX_VALUE], [MAX_VALUE], [[MAX_VALUE, MAX_VALUE]] * MAX_SIZE))
@example(case=(list(range(1, MAX_SIZE + 1)), list(range(MAX_SIZE, 0, -1)), [[1, 1]]))
@example(case=([MAX_VALUE] * MAX_SIZE, [MAX_VALUE] * MAX_SIZE, [[1, 1]] * MAX_SIZE))
@example(case=([1] * MAX_SIZE, [1] * MAX_SIZE, [[MAX_VALUE, MAX_VALUE]] * MAX_SIZE))
def test_maximum_queries_match_segment_model(case: Case) -> None:
    nums1, nums2, queries = case
    expected = reference(nums1, nums2, queries)
    assert Solution().maximumSumQueries(nums1.copy(), nums2.copy(), [q.copy() for q in queries]) == expected


@settings(max_examples=100, derandomize=True)
@given(case=cases(12))
@example(case=([4, 3, 1, 2], [2, 4, 9, 5], [[4, 1], [1, 3], [2, 5]]))
@example(case=([3, 2, 5], [2, 3, 4], [[4, 4], [3, 2], [1, 1]]))
@example(case=([2, 1], [2, 3], [[3, 3]]))
@example(case=([1], [1], [[1, 1], [2, 1], [1, 2]]))
@example(case=([1, MAX_VALUE], [MAX_VALUE, 1], [[MAX_VALUE, MAX_VALUE], [1, 1]]))
def test_reference_matches_direct_scan(case: Case) -> None:
    nums1, nums2, queries = case
    expected = [
        max((a + b for a, b in zip(nums1, nums2, strict=True) if a >= x and b >= y), default=-1)
        for x, y in queries
    ]
    assert reference(nums1, nums2, queries) == expected
