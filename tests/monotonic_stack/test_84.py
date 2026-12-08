from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.monotonic_stack.problem_84 import Solution

LIMIT = 10**5
MAX_HEIGHT = 10**4


def reference(heights: list[int]) -> int:
    # 按高度降序激活柱子，用并查集统计连续宽度，独立于单调栈实现。
    parent = list(range(len(heights)))
    width = [1] * len(heights)
    active = [False] * len(heights)

    def find(index: int) -> int:
        while parent[index] != index:
            parent[index] = parent[parent[index]]
            index = parent[index]
        return index

    answer = 0
    for index in sorted(range(len(heights)), key=heights.__getitem__, reverse=True):
        active[index] = True
        for neighbor in (index - 1, index + 1):
            if 0 <= neighbor < len(heights) and active[neighbor]:
                root, other = find(index), find(neighbor)
                if width[root] < width[other]:
                    root, other = other, root
                parent[other] = root
                width[root] += width[other]
        answer = max(answer, heights[index] * width[find(index)])
    return answer


@settings(max_examples=100, derandomize=True, deadline=None)
@given(heights=st.lists(st.integers(0, MAX_HEIGHT), min_size=1, max_size=LIMIT))
@example(heights=[2, 1, 5, 6, 2, 3])
@example(heights=[2, 4])
@example(heights=[0])
@example(heights=[MAX_HEIGHT])
@example(heights=[0] * LIMIT)
@example(heights=[MAX_HEIGHT] * LIMIT)
@example(heights=[0] * (LIMIT - 1) + [MAX_HEIGHT])
@example(heights=[MAX_HEIGHT] * (LIMIT - 1) + [0])
@example(heights=[0, MAX_HEIGHT] * (LIMIT // 2))
@example(heights=list(range(MAX_HEIGHT + 1)))
@example(heights=list(range(MAX_HEIGHT, -1, -1)))
@example(heights=[2, 2, 2])
@example(heights=[2, 1, 2])
@example(heights=[3, 0, 3])
@example(heights=[1, 3, 3, 1, 3, 3, 1])
def test_largest_rectangle_area_matches_reference(heights: list[int]) -> None:
    expected = reference(heights)
    assert Solution().largestRectangleArea(heights.copy()) == expected
