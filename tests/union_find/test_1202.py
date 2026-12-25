from string import ascii_lowercase

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.union_find.problem_1202 import Solution

MAX_SIZE = 10**5
MAX_PAIRS = 10**5


def reference(s: str, pairs: list[list[int]]) -> str:
    graph: list[list[int]] = [[] for _ in s]
    for a, b in pairs:
        graph[a].append(b)
        graph[b].append(a)
    visited: set[int] = set()
    result = list(s)
    for start in range(len(s)):
        if start in visited:
            continue
        visited.add(start)
        pending = [start]
        indices = []
        while pending:
            node = pending.pop()
            indices.append(node)
            for neighbor in graph[node]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    pending.append(neighbor)
        for index, char in zip(sorted(indices), sorted(s[index] for index in indices), strict=True):
            result[index] = char
    return "".join(result)


@st.composite
def cases(draw: st.DrawFn) -> tuple[str, list[list[int]]]:
    s = draw(st.text(ascii_lowercase, min_size=1, max_size=MAX_SIZE))
    index = st.integers(0, len(s) - 1)
    pairs = draw(st.lists(st.tuples(index, index), min_size=0, max_size=MAX_PAIRS))
    return s, [list(pair) for pair in pairs]


@settings(max_examples=100, derandomize=True)
@given(case=cases())
@example(case=("dcab", [[0, 3], [1, 2]]))
@example(case=("dcab", [[0, 3], [1, 2], [0, 2]]))
@example(case=("cba", [[0, 1], [1, 2]]))
@example(case=("a", []))
@example(case=("z", [[0, 0]]))
@example(case=("za", [[0, 1], [1, 0], [0, 1]]))
@example(case=("aaaa", [[0, 1], [1, 2], [2, 3]]))
@example(case=("abcd", [[0, 3], [1, 2], [0, 2]]))
@example(case=("zaybxc", [[0, 2], [2, 4], [1, 3], [3, 5]]))
@example(case=("z" * MAX_SIZE, []))
@example(case=("a", [[0, 0]] * MAX_PAIRS))
@example(case=("za", [[0, 1]] * MAX_PAIRS))
@example(case=("z" * (MAX_SIZE - 1) + "a", [[i, i + 1] for i in range(MAX_SIZE - 1)]))
@example(case=("za" * (MAX_SIZE // 2), [[i, i + 1] for i in range(MAX_SIZE - 1)] + [[0, MAX_SIZE - 1]]))
@example(case=("z" + "a" * (MAX_SIZE - 1), [[0, MAX_SIZE - 1]]))
def test_smallest_string_matches_connected_components(case: tuple[str, list[list[int]]]) -> None:
    s, pairs = case
    expected = reference(s, pairs)
    assert Solution().smallestStringWithSwaps(s, [pair.copy() for pair in pairs]) == expected
