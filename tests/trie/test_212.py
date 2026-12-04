from collections import Counter

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.trie.problem_212 import Solution

alphabet = "abcdefghijklmnopqrstuvwxyz"


@st.composite
def search_cases(draw: st.DrawFn) -> tuple[list[list[str]], list[str]]:
    rows = draw(st.integers(1, 12))
    columns = draw(st.integers(1, 12))
    cells = draw(
        st.lists(
            st.sampled_from(alphabet), min_size=rows * columns, max_size=rows * columns
        )
    )
    board = [cells[i : i + columns] for i in range(0, len(cells), columns)]
    words = draw(
        st.lists(
            st.text(alphabet, min_size=1, max_size=10),
            min_size=1,
            max_size=30000,
            unique=True,
        )
    )
    # Include real paths and their prefixes alongside unrelated candidates.
    row = draw(st.integers(0, rows - 1))
    column = draw(st.integers(0, columns - 1))
    visited = {(row, column)}
    path = board[row][column]
    for _ in range(draw(st.integers(0, 9))):
        neighbors = [
            (r, c)
            for r, c in (
                (row - 1, column),
                (row + 1, column),
                (row, column - 1),
                (row, column + 1),
            )
            if 0 <= r < rows and 0 <= c < columns and (r, c) not in visited
        ]
        if not neighbors:
            break
        row, column = draw(st.sampled_from(neighbors))
        visited.add((row, column))
        path += board[row][column]
    candidates = list(
        dict.fromkeys([path[:i] for i in range(1, len(path) + 1)] + words)
    )
    return board, candidates[:30000]


def reference_words(board: list[list[str]], words: list[str]) -> set[str]:
    rows, columns = len(board), len(board[0])
    counts = Counter(char for row in board for char in row)

    def exists(word: str) -> bool:
        if Counter(word) - counts:
            return False

        def walk(row: int, column: int, index: int, used: int) -> bool:
            bit = 1 << (row * columns + column)
            if used & bit or board[row][column] != word[index]:
                return False
            if index == len(word) - 1:
                return True
            return any(
                walk(r, c, index + 1, used | bit)
                for r, c in (
                    (row - 1, column),
                    (row + 1, column),
                    (row, column - 1),
                    (row, column + 1),
                )
                if 0 <= r < rows and 0 <= c < columns
            )

        return any(walk(r, c, 0, 0) for r in range(rows) for c in range(columns))

    return {word for word in words if exists(word)}


@settings(max_examples=100, derandomize=True)
@given(case=search_cases())
@example(
    case=(
        [list("oaan"), list("etae"), list("ihkr"), list("iflv")],
        ["oath", "pea", "eat", "rain"],
    )
)
@example(case=([list("ab"), list("cd")], ["abcb"]))
@example(case=([["a"]], ["a"]))
@example(case=([["z"]], ["a", "z", "zz"]))
@example(case=([list("abcdefghij")], ["a", "ab", "abcdefghij", "jihgfedcba"]))
@example(case=([[char] for char in "abcdefghijkl"], ["abcdefghij", "lkjihgfedc"]))
@example(case=([list("ab"), list("cd")], ["ad", "acdb", "abdc", "aba"]))
@example(case=([list("aaa"), list("aaa")], ["a", "aa", "aaaaaa", "aaaaaaa"]))
@example(case=([["a"] * 12 for _ in range(12)], ["a" * 10, "b"]))
@example(
    case=(
        [["a"]],
        ["a"]
        + [
            f"z{a}{b}{c}{d}"
            for a in alphabet
            for b in alphabet
            for c in alphabet
            for d in alphabet
        ][:29999],
    )
)
def test_find_words_matches_reference(case: tuple[list[list[str]], list[str]]) -> None:
    board, words = case
    expected = reference_words(board, words)
    actual = Solution().findWords([row.copy() for row in board], words.copy())
    assert actual is not None
    assert set(actual) == expected
    assert len(actual) == len(set(actual))
