from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.graph.problem_1192 import Solution

MAX_NODES = 10**5
MAX_EDGES = 10**5


def reference(n: int, connections: list[list[int]]) -> set[tuple[int, int]]:
    graph: list[list[int]] = [[] for _ in range(n)]
    for u, v in connections:
        graph[u].append(v)
        graph[v].append(u)
    parents = [-1] * n
    depths = [0] * n
    parents[0] = 0
    stack = [0]
    while stack:
        node = stack.pop()
        for neighbor in graph[node]:
            if parents[neighbor] == -1:
                parents[neighbor] = node
                depths[neighbor] = depths[node] + 1
                stack.append(neighbor)
    # 非树边形成基本环；用并查集跳过已被环覆盖的树边。
    jumps = list(range(n))

    def find(node: int) -> int:
        while jumps[node] != node:
            jumps[node] = jumps[jumps[node]]
            node = jumps[node]
        return node

    for u, v in connections:
        if parents[u] == v or parents[v] == u:
            continue
        u, v = find(u), find(v)
        while u != v:
            if depths[u] < depths[v]:
                u, v = v, u
            jumps[u] = find(parents[u])
            u = jumps[u]
    return {(min(node, parents[node]), max(node, parents[node])) for node in range(1, n)
            if jumps[node] == node}


@st.composite
def cases(draw: st.DrawFn) -> tuple[int, list[list[int]]]:
    n = draw(st.integers(2, MAX_NODES))
    priorities = memoryview(draw(st.binary(min_size=0, max_size=4 * n)))
    order = sorted(range(n), key=lambda node:
                   int.from_bytes(priorities[node * 4:node * 4 + 4], "little")
                   if node * 4 + 4 <= len(priorities) else node)
    encoded_parents = memoryview(draw(st.binary(min_size=0, max_size=4 * (n - 1))))
    edges: set[tuple[int, int]] = set()
    for index in range(1, n):
        offset = 4 * (index - 1)
        parent = (int.from_bytes(encoded_parents[offset:offset + 4], "little") % index
                  if offset + 4 <= len(encoded_parents) else index - 1)
        u, v = order[index], order[parent]
        edges.add((min(u, v), max(u, v)))
    budget = min(MAX_EDGES - (n - 1), n * (n - 1) // 2 - (n - 1))
    encoded_edges = memoryview(draw(st.binary(min_size=0, max_size=8 * budget)))
    for offset in range(0, len(encoded_edges) - 7, 8):
        rank = int.from_bytes(encoded_edges[offset:offset + 8], "little") % (n * (n - 1))
        u, v = divmod(rank, n - 1)
        if v >= u:
            v += 1
        edges.add((min(u, v), max(u, v)))
    return n, [[u, v] for u, v in edges]


@settings(max_examples=100, derandomize=True, deadline=None)
@given(case=cases())
@example(case=(4, [[0, 1], [1, 2], [2, 0], [1, 3]]))
@example(case=(2, [[0, 1]]))
@example(case=(2, [[1, 0]]))
@example(case=(3, [[0, 1], [1, 2]]))
@example(case=(3, [[0, 1], [1, 2], [2, 0]]))
@example(case=(5, [[0, 1], [1, 2], [2, 0], [2, 3], [3, 4], [4, 2]]))
@example(case=(6, [[0, 1], [1, 2], [2, 0], [2, 3], [3, 4], [4, 5], [5, 3]]))
@example(case=(5, [[u, v] for u in range(5) for v in range(u + 1, 5)]))
@example(case=(MAX_NODES, [[node, node + 1] for node in range(MAX_NODES - 1)]))
@example(case=(MAX_NODES, [[node + 1, node] for node in range(MAX_NODES - 1)]))
@example(case=(MAX_NODES, [[0, node] for node in range(1, MAX_NODES)]))
@example(case=(MAX_NODES, [[node, MAX_NODES - 1] for node in range(MAX_NODES - 1)]))
@example(case=(MAX_NODES, [[node, node + 1] for node in range(MAX_NODES - 1)]
                         + [[MAX_NODES - 1, 0]]))
@example(case=(MAX_NODES, [[0, 1], [1, 2], [2, 0]]
                         + [[node, node + 1] for node in range(2, MAX_NODES - 1)]))
@example(case=(448, [[u, v] for v in range(1, 447) for u in range(v)]
                   + [[node, 447] for node in range(319)]))
def test_critical_connections_match_cycle_coverage(case: tuple[int, list[list[int]]]) -> None:
    n, connections = case
    expected = reference(n, connections)
    result = Solution().criticalConnections(n, [edge.copy() for edge in connections])
    assert all(len(edge) == 2 for edge in result)
    actual = [tuple(sorted(edge)) for edge in result]
    assert len(actual) == len(set(actual))
    assert set(actual) == expected
