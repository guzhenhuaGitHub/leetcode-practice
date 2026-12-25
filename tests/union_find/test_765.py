from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.union_find.problem_765 import Solution

MAX_COUPLES = 30


def reference(row: list[int]) -> int:
    couples = len(row) // 2
    graph: list[list[int]] = [[] for _ in range(couples)]
    for seat in range(0, len(row), 2):
        a, b = row[seat] // 2, row[seat + 1] // 2
        graph[a].append(b)
        graph[b].append(a)
    visited: set[int] = set()
    components = 0
    for start in range(couples):
        if start in visited:
            continue
        components += 1
        visited.add(start)
        pending = [start]
        while pending:
            node = pending.pop()
            for neighbor in graph[node]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    pending.append(neighbor)
    return couples - components


@st.composite
def cases(draw: st.DrawFn) -> list[int]:
    couples = draw(st.sampled_from(range(2, MAX_COUPLES + 1, 2)))
    return list(draw(st.permutations(range(2 * couples))))


@settings(max_examples=100, derandomize=True)
@given(row=cases())
@example(row=[0, 2, 1, 3])
@example(row=[3, 2, 0, 1])
@example(row=[0, 1, 2, 3])
@example(row=[0, 3, 2, 1])
@example(row=[1, 2, 0, 3])
@example(row=[0, 2, 1, 4, 3, 6, 5, 7])
@example(row=[0, 2, 1, 3, 4, 6, 5, 7])
@example(row=list(range(2 * MAX_COUPLES)))
@example(row=list(reversed(range(2 * MAX_COUPLES))))
@example(row=[0] + [person for couple in range(1, MAX_COUPLES) for person in (2 * couple, 2 * couple - 1)] + [2 * MAX_COUPLES - 1])
@example(row=[person for first in range(0, 2 * MAX_COUPLES, 4) for person in (first, first + 2, first + 1, first + 3)])
def test_minimum_swaps_matches_component_count(row: list[int]) -> None:
    assert Solution().minSwapsCouples(row.copy()) == reference(row)
