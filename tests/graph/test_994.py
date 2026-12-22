from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.graph.problem_994 import Solution

MAX_SIZE = 10


def reference(grid: list[list[int]]) -> int:
    state = [row.copy() for row in grid]
    rows, columns = len(state), len(state[0])
    minutes = 0
    while any(1 in row for row in state):
        changed = [
            (row, column)
            for row in range(rows)
            for column in range(columns)
            if state[row][column] == 1
            and any(
                0 <= neighbor_row < rows
                and 0 <= neighbor_column < columns
                and state[neighbor_row][neighbor_column] == 2
                for neighbor_row, neighbor_column in (
                    (row - 1, column),
                    (row + 1, column),
                    (row, column - 1),
                    (row, column + 1),
                )
            )
        ]
        if not changed:
            return -1
        for row, column in changed:
            state[row][column] = 2
        minutes += 1
    return minutes


@st.composite
def grids(draw: st.DrawFn) -> list[list[int]]:
    rows = draw(st.integers(1, MAX_SIZE))
    columns = draw(st.integers(1, MAX_SIZE))
    cells = draw(st.lists(st.integers(0, 2), min_size=rows * columns, max_size=rows * columns))
    return [cells[start:start + columns] for start in range(0, len(cells), columns)]


@settings(max_examples=100, derandomize=True)
@given(grid=grids())
@example(grid=[[2, 1, 1], [1, 1, 0], [0, 1, 1]])
@example(grid=[[2, 1, 1], [0, 1, 1], [1, 0, 1]])
@example(grid=[[0, 2]])
@example(grid=[[0]])
@example(grid=[[1]])
@example(grid=[[2]])
@example(grid=[[0] * MAX_SIZE for _ in range(MAX_SIZE)])
@example(grid=[[1] * MAX_SIZE for _ in range(MAX_SIZE)])
@example(grid=[[2] * MAX_SIZE for _ in range(MAX_SIZE)])
@example(grid=[[2] + [1] * (MAX_SIZE - 1)])
@example(grid=[[2]] + [[1] for _ in range(MAX_SIZE - 1)])
@example(grid=[[2] + [1] * (MAX_SIZE - 2) + [2]])
@example(grid=[[2, 0], [0, 1]])
@example(grid=[[2, 1, 1], [1, 1, 2]])
@example(grid=[[2] + [1] * (MAX_SIZE - 1)]
         + [[1] * MAX_SIZE for _ in range(MAX_SIZE - 1)])
@example(grid=[[1] * MAX_SIZE for _ in range(MAX_SIZE - 1)]
         + [[1] * (MAX_SIZE - 1) + [2]])
def test_rotting_minutes_match_simulation(grid: list[list[int]]) -> None:
    expected = reference(grid)
    assert Solution().orangesRotting([row.copy() for row in grid]) == expected
