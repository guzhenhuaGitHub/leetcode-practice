from itertools import combinations, islice
from math import isqrt

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.union_find.problem_1579 import Solution

MAX_NODES = 10**5
MAX_EDGES = 10**5


def component_count(graph: list[list[tuple[int, int]]], allowed: tuple[int, ...]) -> int:
    visited = bytearray(len(graph))
    count = 0
    for start in range(1, len(graph)):
        if visited[start]:
            continue
        count += 1
        visited[start] = 1
        pending = [start]
        while pending:
            for neighbor, edge_type in graph[pending.pop()]:
                if edge_type in allowed and not visited[neighbor]:
                    visited[neighbor] = 1
                    pending.append(neighbor)
    return count


def reference(n: int, edges: list[list[int]]) -> int:
    if len(edges) < n - 1:
        return -1
    graph: list[list[tuple[int, int]]] = [[] for _ in range(n + 1)]
    for edge_type, a, b in edges:
        graph[a].append((b, edge_type))
        graph[b].append((a, edge_type))
    shared = component_count(graph, (3,))
    if shared == 1:
        return len(edges) - n + 1
    if component_count(graph, (1, 3)) != 1 or component_count(graph, (2, 3)) != 1:
        return -1
    # 共享分量内部共保留 n-shared 条边，两人各用 shared-1 条边连接分量。
    return len(edges) - n - shared + 2


def decode_edge(rank: int, pairs: int) -> list[int]:
    edge_type, pair = divmod(rank, pairs)
    b = (1 + isqrt(8 * pair + 1)) // 2 + 1
    a = pair - (b - 1) * (b - 2) // 2 + 1
    return [edge_type + 1, a, b]


@st.composite
def cases(draw: st.DrawFn) -> tuple[int, list[list[int]]]:
    # n=1 时边数上限为 0，与至少一条边冲突，没有合法输入。
    n = draw(st.integers(2, MAX_NODES))
    pairs = n * (n - 1) // 2
    limit = min(MAX_EDGES, 3 * pairs)
    if draw(st.booleans()):
        ranks = draw(st.lists(st.integers(0, 3 * pairs - 1), min_size=1, max_size=limit, unique=True))
        return n, [decode_edge(rank, pairs) for rank in ranks]
    edges = [[3, node, node + 1] for node in range(1, n)]
    ranks = draw(st.lists(st.integers(0, 2 * pairs - 1), max_size=limit - len(edges), unique=True))
    edges.extend(decode_edge(rank, pairs) for rank in ranks)
    if draw(st.booleans()):
        edges.reverse()
    return n, edges


@settings(max_examples=100, derandomize=True)
@given(case=cases())
@example(case=(4, [[3, 1, 2], [3, 2, 3], [1, 1, 3], [1, 2, 4], [1, 1, 2], [2, 3, 4]]))
@example(case=(4, [[3, 1, 2], [3, 2, 3], [1, 1, 4], [2, 1, 4]]))
@example(case=(4, [[3, 2, 3], [1, 1, 2], [2, 3, 4]]))
@example(case=(2, [[3, 1, 2]]))
@example(case=(2, [[1, 1, 2]]))
@example(case=(2, [[2, 1, 2]]))
@example(case=(2, [[1, 1, 2], [2, 1, 2]]))
@example(case=(2, [[1, 1, 2], [2, 1, 2], [3, 1, 2]]))
@example(case=(3, [[3, 1, 2], [3, 2, 3], [3, 1, 3]]))
@example(case=(3, [[1, 1, 2], [1, 2, 3], [2, 1, 2], [2, 2, 3], [3, 1, 3]]))
@example(case=(3, [[3, 1, 3], [2, 2, 3], [2, 1, 2], [1, 2, 3], [1, 1, 2]]))
@example(case=(3, [[1, 1, 2], [1, 2, 3], [1, 1, 3]]))
@example(case=(3, [[2, 1, 2], [2, 2, 3], [2, 1, 3]]))
@example(case=(MAX_NODES, [[3, 1, MAX_NODES]]))
@example(case=(MAX_NODES, [[3, node, node + 1] for node in range(1, MAX_NODES)] + [[3, 1, MAX_NODES]]))
@example(case=(259, [list(edge) for edge in islice(((kind, a, b) for kind in (1, 2, 3) for a, b in combinations(range(1, 260), 2)), MAX_EDGES)]))
def test_maximum_removals_matches_shared_components(case: tuple[int, list[list[int]]]) -> None:
    n, edges = case
    assert Solution().maxNumEdgesToRemove(n, [edge.copy() for edge in edges]) == reference(n, edges)
