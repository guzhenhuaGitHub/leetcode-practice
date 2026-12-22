from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.graph.problem_200 import Solution

MAX_SIZE = 300


def reference(grid: list[list[str]]) -> int:
    columns = len(grid[0])
    parents: dict[int, int] = {}
    count = 0

    def find(cell: int) -> int:
        while parents[cell] != cell:
            parents[cell] = parents[parents[cell]]
            cell = parents[cell]
        return cell

    for row, values in enumerate(grid):
        for column, value in enumerate(values):
            if value != "1":
                continue
            cell = row * columns + column
            parents[cell] = cell
            count += 1
            for neighbor in (cell - columns if row else -1, cell - 1 if column else -1):
                if neighbor in parents:
                    left, right = find(cell), find(neighbor)
                    if left != right:
                        parents[left] = right
                        count -= 1
    return count


@st.composite
def grids(draw: st.DrawFn) -> list[list[str]]:
    rows = draw(st.integers(1, MAX_SIZE))
    columns = draw(st.integers(1, MAX_SIZE))
    background = draw(st.sampled_from(("0", "1")))
    cells = draw(st.lists(st.integers(0, rows * columns - 1), max_size=rows * columns))
    grid = [[background] * columns for _ in range(rows)]
    for cell in cells:
        grid[cell // columns][cell % columns] = "1" if background == "0" else "0"
    return grid


@settings(max_examples=100, derandomize=True)
@given(grid=grids())
@example(grid=[list(row) for row in ("11110", "11010", "11000", "00000")])
@example(grid=[list(row) for row in ("11000", "11000", "00100", "00011")])
@example(grid=[["0"]])
@example(grid=[["1"]])
@example(grid=[list("10" * (MAX_SIZE // 2))])
@example(grid=[["1"], ["0"]] * (MAX_SIZE // 2))
@example(grid=[["0"] * MAX_SIZE for _ in range(MAX_SIZE)])
@example(grid=[["1"] * MAX_SIZE for _ in range(MAX_SIZE)])
@example(grid=[[str((row + column) % 2) for column in range(MAX_SIZE)]
               for row in range(MAX_SIZE)])
@example(grid=[list("10"), list("01")])
@example(grid=[list("111"), list("101"), list("111")])
@example(grid=[list("101"), list("111")])
def test_islands_match_components(grid: list[list[str]]) -> None:
    expected = reference(grid)
    assert Solution().numIslands([row.copy() for row in grid]) == expected
