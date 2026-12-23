from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.graph.problem_802 import Solution

MAX_NODES = 10**4
MAX_EDGES = 4 * 10**4


def reference(graph: list[list[int]]) -> list[int]:
    predecessors: list[list[int]] = [[] for _ in graph]
    degrees = [len(neighbors) for neighbors in graph]
    for u, neighbors in enumerate(graph):
        for v in neighbors:
            predecessors[v].append(u)
    removable = [node for node, degree in enumerate(degrees) if degree == 0]
    while removable:
        node = removable.pop()
        for predecessor in predecessors[node]:
            degrees[predecessor] -= 1
            if degrees[predecessor] == 0:
                removable.append(predecessor)
    return [node for node, degree in enumerate(degrees) if degree == 0]


@st.composite
def graphs(draw: st.DrawFn) -> list[list[int]]:
    n = draw(st.integers(1, MAX_NODES))
    # 一次生成边编码，避免逐边抽样的开销。
    encoded = memoryview(draw(st.binary(min_size=4, max_size=4 * min(MAX_EDGES, n * n))))
    neighbors: dict[int, set[int]] = {}
    for offset in range(0, len(encoded) - 3, 4):
        rank = int.from_bytes(encoded[offset:offset + 4], "little") % (n * n)
        u, v = divmod(rank, n)
        if u not in neighbors:
            neighbors[u] = set()
        neighbors[u].add(v)
    return [sorted(neighbors.get(node, ())) for node in range(n)]


@settings(max_examples=100, derandomize=True)
@given(graph=graphs())
@example(graph=[[1, 2], [2, 3], [5], [0], [5], [], []])
@example(graph=[[1, 2, 3, 4], [1, 2], [3, 4], [0, 4], []])
@example(graph=[[0]])
@example(graph=[[1], []])
@example(graph=[[], [1]])
@example(graph=[[1], [0]])
@example(graph=[[1, 2], [0], []])
@example(graph=[[1], [2], []])
@example(graph=[[1], [], [3], [2], []])
@example(graph=[[1, 2], [3], [3], []])
@example(graph=[[1]] + [[] for _ in range(MAX_NODES - 1)])
@example(graph=[[node + 1] if node < MAX_NODES - 1 else [] for node in range(MAX_NODES)])
@example(graph=[[(node + 1) % MAX_NODES] for node in range(MAX_NODES)])
@example(graph=[[node] for node in range(MAX_NODES)])
@example(graph=[list(range(MAX_NODES)) for _ in range(4)]
               + [[] for _ in range(MAX_NODES - 4)])
@example(graph=[list(range(node + 1, MAX_NODES)) for node in range(4)]
               + [list(range(5, 15))] + [[] for _ in range(MAX_NODES - 5)])
def test_safe_nodes_match_terminal_elimination(graph: list[list[int]]) -> None:
    expected = reference(graph)
    assert Solution().eventualSafeNodes([neighbors.copy() for neighbors in graph]) == expected
