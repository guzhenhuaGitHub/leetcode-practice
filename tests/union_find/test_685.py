from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.union_find.problem_685 import Solution

MAX_NODES = 1000


def reference(edges: list[list[int]]) -> list[int]:
    n = len(edges)
    graph: list[list[tuple[int, int]]] = [[] for _ in range(n + 1)]
    indegree = [0] * (n + 1)
    for index, (a, b) in enumerate(edges):
        graph[a].append((b, index))
        indegree[b] += 1
    conflicts = {node for node in range(1, n + 1) if indegree[node] > 1}
    roots = [node for node in range(1, n + 1) if indegree[node] == 0]
    for removed in range(n - 1, -1, -1):
        destination = edges[removed][1]
        if conflicts and destination not in conflicts:
            continue
        root = roots[0] if conflicts else destination
        visited = {root}
        pending = [root]
        while pending:
            for child, index in graph[pending.pop()]:
                if index != removed and child not in visited:
                    visited.add(child)
                    pending.append(child)
        if len(visited) == n:
            return edges[removed].copy()
    raise AssertionError("No deletion restores a rooted tree")


@st.composite
def cases(draw: st.DrawFn) -> list[list[int]]:
    n = draw(st.integers(3, MAX_NODES))
    order = draw(st.permutations(range(1, n + 1)))
    edges = []
    parents = {}
    for index in range(1, n):
        parent = order[draw(st.integers(0, index - 1))]
        child = order[index]
        parents[child] = parent
        edges.append([parent, child])
    destination = draw(st.integers(1, n))
    sources = [node for node in range(1, n + 1) if node != destination and node != parents.get(destination)]
    source = draw(st.sampled_from(sources))
    edges.append([source, destination])
    return list(draw(st.permutations(edges)))


@settings(max_examples=100, derandomize=True)
@given(edges=cases())
@example(edges=[[1, 2], [1, 3], [2, 3]])
@example(edges=[[1, 2], [2, 3], [3, 4], [4, 1], [1, 5]])
@example(edges=[[2, 1], [3, 1], [4, 2], [1, 4]])
@example(edges=[[1, 2], [2, 3], [3, 1]])
@example(edges=[[3, 1], [2, 3], [1, 2]])
@example(edges=[[1, 3], [1, 2], [2, 3]])
@example(edges=[[3, 2], [1, 2], [2, 3]])
@example(edges=[[2, 3], [1, 2], [3, 2]])
@example(edges=[[1, 2], [2, 1], [1, 3]])
@example(edges=[[2, 1], [1, 2], [2, 3]])
@example(edges=[[3, 1], [3, 2], [1, 2]])
@example(edges=[[i, i + 1] for i in range(1, MAX_NODES)] + [[MAX_NODES, 1]])
@example(edges=[[1, i] for i in range(2, MAX_NODES + 1)] + [[2, 3]])
@example(edges=[[1, 2], [2, 1]] + [[i, i + 1] for i in range(2, MAX_NODES)])
def test_redundant_edge_matches_last_valid_deletion(edges: list[list[int]]) -> None:
    assert Solution().findRedundantDirectedConnection([edge.copy() for edge in edges]) == reference(edges)
