from functools import cache

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.dynamic_programming.problem_931 import Solution


def reference(matrix: list[list[int]]) -> int:
    n = len(matrix)

    @cache
    def remaining(row: int, col: int) -> int:
        if row == n - 1:
            return matrix[row][col]
        return matrix[row][col] + min(
            remaining(row + 1, next_col)
            for next_col in range(max(0, col - 1), min(n, col + 2))
        )

    return min(remaining(0, col) for col in range(n))


@st.composite
def matrices(draw: st.DrawFn) -> list[list[int]]:
    n = draw(st.integers(1, 100))
    return draw(st.lists(st.lists(st.integers(-100, 100), min_size=n, max_size=n), min_size=n, max_size=n))


@settings(max_examples=100, derandomize=True)
@given(matrix=matrices())
@example(matrix=[[2, 1, 3], [6, 5, 4], [7, 8, 9]])
@example(matrix=[[-19, 57], [-40, -5]])
@example(matrix=[[-100]])
@example(matrix=[[100]])
@example(matrix=[[0]])
@example(matrix=[[-100] * 100 for _ in range(100)])
@example(matrix=[[100] * 100 for _ in range(100)])
@example(matrix=[[0] * 100 for _ in range(100)])
@example(matrix=[[-100, 100, 100], [100, -100, 100], [100, 100, -100]])
@example(matrix=[[100, 100, -100], [100, -100, 100], [-100, 100, 100]])
@example(matrix=[[-100, 100, 100], [100, 100, -100], [-100, 100, 100]])
@example(matrix=[[-100, 100], [-100, 100]])
@example(matrix=[[100, -100], [100, -100]])
def test_falling_path_matches_reference(matrix: list[list[int]]) -> None:
    assert Solution().minFallingPathSum([row.copy() for row in matrix]) == reference(matrix)
