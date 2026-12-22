from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.graph.problem_1129 import Solution

MAX_NODES = 100
MAX_EDGES = 400


def reference(n: int, red_edges: list[list[int]], blue_edges: list[list[int]]) -> list[int]:
    unreachable = 2 * n
    distances = [[unreachable, unreachable] for _ in range(n)]
    distances[0] = [0, 0]
    for _ in range(2 * n - 1):
        updated = [values.copy() for values in distances]
        for color, edges in enumerate((red_edges, blue_edges)):
            for source, target in edges:
                updated[target][color] = min(
                    updated[target][color], distances[source][1 - color] + 1
                )
        if updated == distances:
            break
        distances = updated
    return [value if value < unreachable else -1 for value in map(min, distances)]


@st.composite
def graphs(draw: st.DrawFn) -> tuple[int, list[list[int]], list[list[int]]]:
    n = draw(st.integers(1, MAX_NODES))
    edge = st.tuples(st.integers(0, n - 1), st.integers(0, n - 1))
    red_edges = draw(st.lists(edge, min_size=0, max_size=MAX_EDGES))
    blue_edges = draw(st.lists(edge, min_size=0, max_size=MAX_EDGES))
    return n, [list(pair) for pair in red_edges], [list(pair) for pair in blue_edges]


@settings(max_examples=100, derandomize=True)
@given(case=graphs())
@example(case=(3, [[0, 1], [1, 2]], []))
@example(case=(3, [[0, 1]], [[2, 1]]))
@example(case=(1, [], []))
@example(case=(1, [[0, 0]] * MAX_EDGES, [[0, 0]] * MAX_EDGES))
@example(case=(MAX_NODES, [], []))
@example(case=(2, [[0, 1]], []))
@example(case=(2, [], [[0, 1]]))
@example(case=(2, [[1, 0]], [[1, 0]]))
@example(case=(3, [[0, 1], [1, 2]], [[0, 1]]))
@example(case=(3, [[0, 1], [1, 2]], [[1, 1]]))
@example(case=(3, [[0, 0], [0, 1], [0, 1], [1, 2]], [[1, 1], [1, 1], [2, 0]]))
@example(case=(3, [[0, 1], [2, 0]], [[1, 2]]))
@example(case=(4, [[0, 1], [0, 2], [1, 3]], [[2, 1]]))
@example(case=(4, [[0, 1], [1, 2]], [[0, 1], [1, 3]]))
@example(case=(MAX_NODES, [[0, MAX_NODES - 1]] * MAX_EDGES,
               [[MAX_NODES - 1, 0]] * MAX_EDGES))
@example(case=(MAX_NODES, [[i, i + 1] for i in range(MAX_NODES - 1) if i % 2 == 0],
               [[i, i + 1] for i in range(MAX_NODES - 1) if i % 2 == 1]))
@example(case=(MAX_NODES, [[i, i + 1] for i in range(MAX_NODES - 1) if i % 2 == 1],
               [[i, i + 1] for i in range(MAX_NODES - 1) if i % 2 == 0]))
@example(case=(MAX_NODES, [[i, i + 1] for i in range(MAX_NODES - 1)], []))
@example(case=(MAX_NODES, [], [[i, i + 1] for i in range(MAX_NODES - 1)]))
@example(case=(MAX_NODES, [[i, i] for i in range(MAX_NODES)],
               [[i, i] for i in range(MAX_NODES)]))
@example(case=(MAX_NODES, [[i, i + 1] for i in range(MAX_NODES - 1)],
               [[i, i] for i in range(1, MAX_NODES - 1)]))
def test_alternating_distances_match_relaxation(
    case: tuple[int, list[list[int]], list[list[int]]],
) -> None:
    n, red_edges, blue_edges = case
    expected = reference(n, red_edges, blue_edges)
    assert Solution().shortestAlternatingPaths(
        n, [edge.copy() for edge in red_edges], [edge.copy() for edge in blue_edges]
    ) == expected
