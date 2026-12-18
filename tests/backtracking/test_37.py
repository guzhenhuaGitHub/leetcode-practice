from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.backtracking.problem_37 import Solution

EXAMPLE = [
    list(row)
    for row in (
        "53..7....", "6..195...", ".98....6.", "8...6...3", "4..8.3..1",
        "7...2...6", ".6....28.", "...419..5", "....8..79",
    )
]
SOLVED = [
    list(row)
    for row in (
        "534678912", "672195348", "198342567", "859761423", "426853791",
        "713924856", "961537284", "287419635", "345286179",
    )
]
SPARSE = [
    list(row)
    for row in (
        ".......1.", "4........", ".2.......", "....5.4.7", "..8...3..",
        "..1.9....", "3..4..2..", ".5.1.....", "...8.6...",
    )
]


def reference_solutions(board: list[list[str]]) -> list[list[list[str]]]:
    working = [row.copy() for row in board]
    rows, columns, boxes = [0] * 9, [0] * 9, [0] * 9
    empty: list[tuple[int, int]] = []
    results: list[list[list[str]]] = []
    for r in range(9):
        for c in range(9):
            if working[r][c] == ".":
                empty.append((r, c))
            else:
                bit = 1 << (int(working[r][c]) - 1)
                rows[r] |= bit
                columns[c] |= bit
                boxes[r // 3 * 3 + c // 3] |= bit

    def search(offset: int) -> None:
        if offset == len(empty):
            results.append([row.copy() for row in working])
            return
        chosen, candidates, count = offset, 0, 10
        for index in range(offset, len(empty)):
            r, c = empty[index]
            available = 511 & ~(rows[r] | columns[c] | boxes[r // 3 * 3 + c // 3])
            size = available.bit_count()
            if size == 0:
                return
            if size < count:
                chosen, candidates, count = index, available, size
                if count == 1:
                    break
        empty[offset], empty[chosen] = empty[chosen], empty[offset]
        r, c = empty[offset]
        box = r // 3 * 3 + c // 3
        while candidates and len(results) < 2:
            bit = candidates & -candidates
            candidates ^= bit
            working[r][c] = str(bit.bit_length())
            rows[r] |= bit
            columns[c] |= bit
            boxes[box] |= bit
            search(offset + 1)
            rows[r] ^= bit
            columns[c] ^= bit
            boxes[box] ^= bit
            working[r][c] = "."
        empty[offset], empty[chosen] = empty[chosen], empty[offset]

    search(0)
    return results


@st.composite
def boards(draw: st.DrawFn) -> list[list[str]]:
    digits = draw(st.permutations(tuple("123456789")))
    row_order = [
        3 * band + row
        for band in draw(st.permutations((0, 1, 2)))
        for row in draw(st.permutations((0, 1, 2)))
    ]
    column_order = [
        3 * stack + column
        for stack in draw(st.permutations((0, 1, 2)))
        for column in draw(st.permutations((0, 1, 2)))
    ]
    board = [
        [digits[(r * 3 + r // 3 + c) % 9] for c in column_order]
        for r in row_order
    ]
    if draw(st.booleans()):
        board = [list(column) for column in zip(*board, strict=True)]
    holes = draw(st.sets(st.integers(0, 80), min_size=0, max_size=81))
    for position in draw(st.permutations(tuple(sorted(holes)))):
        r, c = divmod(position, 9)
        value = board[r][c]
        board[r][c] = "."
        if len(reference_solutions(board)) != 1:
            board[r][c] = value
    return board


@settings(max_examples=100, derandomize=True)
@given(board=boards())
@example(board=EXAMPLE)
@example(board=SPARSE)
@example(board=SOLVED)
@example(board=[["."] + SOLVED[0][1:]] + [row.copy() for row in SOLVED[1:]])
@example(board=[row[:-1] + ["."] for row in SOLVED])
@example(board=[["."] * 9] + [row.copy() for row in SOLVED[1:]])
@example(board=[
    ["." if r < 3 and c < 3 else SOLVED[r][c] for c in range(9)]
    for r in range(9)
])
def test_sudoku_is_solved_in_place(board: list[list[str]]) -> None:
    expected = reference_solutions(board)
    assert len(expected) == 1
    working = [row.copy() for row in board]
    Solution().solveSudoku(working)
    assert working == expected[0]
