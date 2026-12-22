from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.graph.problem_542 import Solution

MAX_CELLS = 10**4


def reference(mat: list[list[int]]) -> list[list[int]]:
    rows, columns = len(mat), len(mat[0])
    distances = [[0 if value == 0 else MAX_CELLS for value in row] for row in mat]
    for values in distances:
        for column in range(1, columns):
            values[column] = min(values[column], values[column - 1] + 1)
        for column in range(columns - 2, -1, -1):
            values[column] = min(values[column], values[column + 1] + 1)
    for column in range(columns):
        for row in range(1, rows):
            distances[row][column] = min(distances[row][column], distances[row - 1][column] + 1)
        for row in range(rows - 2, -1, -1):
            distances[row][column] = min(distances[row][column], distances[row + 1][column] + 1)
    return distances


@st.composite
def matrices(draw: st.DrawFn) -> list[list[int]]:
    rows = draw(st.integers(1, MAX_CELLS))
    columns = draw(st.integers(1, MAX_CELLS // rows))
    size = rows * columns
    background = draw(st.sampled_from((0, 1)))
    changed = draw(st.lists(st.integers(0, size - 1), max_size=size))
    mat = [[background] * columns for _ in range(rows)]
    for cell in changed:
        mat[cell // columns][cell % columns] = 1 - background
    zero = draw(st.integers(0, size - 1))
    mat[zero // columns][zero % columns] = 0
    return mat


@settings(max_examples=100, derandomize=True)
@given(mat=matrices())
@example(mat=[[0, 0, 0], [0, 1, 0], [0, 0, 0]])
@example(mat=[[0, 0, 0], [0, 1, 0], [1, 1, 1]])
@example(mat=[[0]])
@example(mat=[[0, 1]])
@example(mat=[[1, 0]])
@example(mat=[[0], [1]])
@example(mat=[[1], [0]])
@example(mat=[[0] + [1] * (MAX_CELLS - 1)])
@example(mat=[[1] * (MAX_CELLS - 1) + [0]])
@example(mat=[[0]] + [[1] for _ in range(MAX_CELLS - 1)])
@example(mat=[[1] for _ in range(MAX_CELLS - 1)] + [[0]])
@example(mat=[[0] * 100 for _ in range(100)])
@example(mat=[[0] + [1] * 99] + [[1] * 100 for _ in range(99)])
@example(mat=[[1] * 100 for _ in range(99)] + [[1] * 99 + [0]])
@example(mat=[[int((row + column) % 2) for column in range(100)] for row in range(100)])
@example(mat=[[0, 1, 1, 0], [1, 1, 1, 1], [0, 1, 1, 0]])
@example(mat=[[1, 1, 1], [1, 0, 1], [1, 1, 1]])
def test_distances_match_separable_model(mat: list[list[int]]) -> None:
    expected = reference(mat)
    assert Solution().updateMatrix([row.copy() for row in mat]) == expected
