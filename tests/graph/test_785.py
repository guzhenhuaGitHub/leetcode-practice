from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.graph.problem_785 import Solution

MAX_NODES = 100


def reference(graph: list[list[int]]) -> bool:
    n = len(graph)
    parents = list(range(2 * n))
    sizes = [1] * (2 * n)

    def find(node: int) -> int:
        while parents[node] != node:
            parents[node] = parents[parents[node]]
            node = parents[node]
        return node

    for u, neighbors in enumerate(graph):
        for v in neighbors:
            if u >= v:
                continue
            for left, right in ((u, v + n), (u + n, v)):
                left, right = find(left), find(right)
                if left == right:
                    continue
                if sizes[left] < sizes[right]:
                    left, right = right, left
                parents[right] = left
                sizes[left] += sizes[right]
    return all(find(node) != find(node + n) for node in range(n))


@st.composite
def graphs(draw: st.DrawFn) -> list[list[int]]:
    n = draw(st.integers(1, MAX_NODES))
    if n == 1:
        return [[]]
    edge = st.tuples(st.integers(0, n - 1), st.integers(0, n - 2))
    pairs = draw(st.lists(edge, min_size=0, max_size=n * (n - 1) // 2))
    neighbors: list[set[int]] = [set() for _ in range(n)]
    for u, rank in pairs:
        v = rank + (rank >= u)
        neighbors[u].add(v)
        neighbors[v].add(u)
    return [list(values) for values in neighbors]


@settings(max_examples=100, derandomize=True)
@given(graph=graphs())
@example(graph=[[1, 2, 3], [0, 2], [0, 1, 3], [0, 2]])
@example(graph=[[1, 3], [0, 2], [1, 3], [0, 2]])
@example(graph=[[]])
@example(graph=[[1], [0]])
@example(graph=[[], []])
@example(graph=[[], [2], [1], []])
@example(graph=[[], [2, 3], [1, 3], [1, 2]])
@example(graph=[[] for _ in range(MAX_NODES)])
@example(graph=[list(range(1, MAX_NODES))] + [[0] for _ in range(MAX_NODES - 1)])
@example(graph=[
    ([u - 1] if u else []) + ([u + 1] if u < MAX_NODES - 1 else [])
    for u in range(MAX_NODES)
])
@example(graph=[[(u - 1) % MAX_NODES, (u + 1) % MAX_NODES] for u in range(MAX_NODES)])
@example(graph=[
    [(u - 1) % (MAX_NODES - 1), (u + 1) % (MAX_NODES - 1)]
    for u in range(MAX_NODES - 1)
] + [[]])
@example(graph=[
    [v for v in range(MAX_NODES) if v != u] for u in range(MAX_NODES)
])
@example(graph=[
    [v for v in range(MAX_NODES) if (u < MAX_NODES // 2) != (v < MAX_NODES // 2)]
    for u in range(MAX_NODES)
])
def test_bipartite_matches_equivalence_model(graph: list[list[int]]) -> None:
    expected = reference(graph)
    assert Solution().isBipartite([neighbors.copy() for neighbors in graph]) is expected
