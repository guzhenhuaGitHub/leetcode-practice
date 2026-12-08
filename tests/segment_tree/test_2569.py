from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.segment_tree.problem_2569 import Solution

LIMIT = 10**5


@st.composite
def query_cases(draw: st.DrawFn) -> tuple[list[int], list[int], list[list[int]]]:
    nums1 = draw(st.lists(st.integers(0, 1), min_size=1, max_size=LIMIT))
    n = len(nums1)
    nums2 = draw(st.lists(st.integers(0, 10**9), min_size=n, max_size=n))

    @st.composite
    def flip(draw: st.DrawFn) -> list[int]:
        left = draw(st.integers(0, n - 1))
        right = draw(st.integers(left, n - 1))
        return [1, left, right]

    queries = draw(
        st.lists(
            st.one_of(
                flip(),
                st.integers(0, 10**6).map(lambda p: [2, p, 0]),
                st.just([3, 0, 0]),
            ),
            min_size=1,
            max_size=LIMIT,
        )
    )
    return nums1, nums2, queries


def reference(
    nums1: list[int], nums2: list[int], queries: list[list[int]]
) -> list[int]:
    # 用整数位集合表示独立模型，避免最大边界下逐项翻转。
    bits = int("".join(map(str, reversed(nums1))), 2)
    total = sum(nums2)
    result = []
    for kind, first, last in queries:
        if kind == 1:
            bits ^= ((1 << (last - first + 1)) - 1) << first
        elif kind == 2:
            total += bits.bit_count() * first
        else:
            result.append(total)
    return result


@settings(max_examples=100, derandomize=True, deadline=None)
@given(case=query_cases())
@example(case=([1, 0, 1], [0, 0, 0], [[1, 1, 1], [2, 1, 0], [3, 0, 0]]))
@example(case=([1], [5], [[2, 0, 0], [3, 0, 0]]))
@example(case=([0], [0], [[1, 0, 0]]))
@example(case=([1], [10**9], [[3, 0, 0], [2, 10**6, 0], [3, 0, 0]]))
@example(case=([0, 1, 0], [1, 2, 3], [[1, 0, 2], [1, 0, 2], [2, 2, 0], [3, 0, 0]]))
@example(case=([0, 1, 0], [0, 0, 0], [[1, 0, 1], [1, 1, 2], [2, 3, 0], [3, 0, 0]]))
@example(
    case=(
        [0, 1, 1, 0, 1, 0, 0, 1, 0, 0, 0, 0, 1, 1, 0, 1, 1, 0, 1],
        [6, 10, 9, 14, 32, 15, 18, 26, 8, 25, 44, 8, 19, 47, 37, 19, 5, 28, 40],
        [
            [1, 12, 15],
            [1, 13, 18],
            [2, 15, 0],
            [1, 11, 15],
            [2, 3, 0],
            [1, 3, 11],
            [1, 17, 17],
            [3, 0, 0],
            [2, 30, 0],
            [2, 6, 0],
            [2, 14, 0],
            [1, 7, 14],
            [2, 30, 0],
            [3, 0, 0],
            [1, 11, 18],
            [3, 0, 0],
            [3, 0, 0],
        ],
    )
)
@example(case=([0] * LIMIT, [0] * LIMIT, [[1, 0, LIMIT - 1], [2, 10**6, 0], [3, 0, 0]]))
@example(case=([1] * LIMIT, [10**9] * LIMIT, [[2, 10**6, 0], [3, 0, 0]]))
@example(case=([1], [0], [[2, 10**6, 0]] * (LIMIT - 1) + [[3, 0, 0]]))
@example(case=([0] * LIMIT, [0] * LIMIT, [[3, 0, 0]] * LIMIT))
def test_handle_query_matches_reference(
    case: tuple[list[int], list[int], list[list[int]]],
) -> None:
    nums1, nums2, queries = case
    expected = reference(nums1, nums2, queries)
    assert (
        Solution().handleQuery(nums1.copy(), nums2.copy(), [q.copy() for q in queries])
        == expected
    )
