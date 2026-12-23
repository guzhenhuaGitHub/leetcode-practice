from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.graph.problem_2192 import Solution

MAX_NODES = 1000
MAX_EDGES = 2000


def reference(n: int, edges: list[list[int]]) -> list[list[int]]:
    outgoing: list[list[int]] = [[] for _ in range(n)]
    for u, v in edges:
        outgoing[u].append(v)
    ancestors: list[list[int]] = [[] for _ in range(n)]
    for source in range(n):
        seen = {source}
        stack = [source]
        while stack:
            for neighbor in outgoing[stack.pop()]:
                if neighbor not in seen:
                    seen.add(neighbor)
                    ancestors[neighbor].append(source)
                    stack.append(neighbor)
    return ancestors


@st.composite
def cases(draw: st.DrawFn) -> tuple[int, list[list[int]]]:
    n = draw(st.integers(1, MAX_NODES))
    if n == 1:
        return n, []
    order = draw(st.permutations(range(n)))
    ranks = draw(st.sets(st.integers(0, n * (n - 1) - 1),
                        max_size=min(MAX_EDGES, n * (n - 1) // 2)))
    edges: set[tuple[int, int]] = set()
    for rank in ranks:
        u, v = divmod(rank, n - 1)
        if v >= u:
            v += 1
        if u > v:
            u, v = v, u
        edges.add((order[u], order[v]))
    return n, [[u, v] for u, v in sorted(edges)]


@settings(max_examples=100, derandomize=True, deadline=None)
@given(case=cases())
@example(case=(8, [[0, 3], [0, 4], [1, 3], [2, 4], [2, 7], [3, 5], [3, 6], [3, 7], [4, 6]]))
@example(case=(5, [[0, 1], [0, 2], [0, 3], [0, 4], [1, 2], [1, 3], [1, 4], [2, 3], [2, 4], [3, 4]]))
@example(case=(1, []))
@example(case=(2, [[0, 1]]))
@example(case=(2, [[1, 0]]))
@example(case=(3, [[0, 1], [0, 2], [1, 2]]))
@example(case=(4, [[3, 1], [3, 2], [1, 0], [2, 0]]))
@example(case=(5, [[4, 2], [2, 0], [3, 1]]))
@example(case=(MAX_NODES, []))
@example(case=(MAX_NODES, [[node, node + 1] for node in range(MAX_NODES - 1)]))
@example(case=(MAX_NODES, [[node, node - 1] for node in range(MAX_NODES - 1, 0, -1)]))
@example(case=(MAX_NODES, [[0, node] for node in range(1, MAX_NODES)]))
@example(case=(MAX_NODES, [[node, MAX_NODES - 1] for node in range(MAX_NODES - 1)]))
@example(case=(MAX_NODES, [[node, node + 1] for node in range(MAX_NODES - 1)]
                         + [[0, node] for node in range(2, MAX_NODES)]
                         + [[1, 3], [1, 4], [1, 5]]))
def test_ancestors_match_reachability(case: tuple[int, list[list[int]]]) -> None:
    n, edges = case
    expected = reference(n, edges)
    assert Solution().getAncestors(n, [edge.copy() for edge in edges]) == expected
