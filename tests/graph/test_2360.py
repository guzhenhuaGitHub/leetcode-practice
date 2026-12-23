from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.graph.problem_2360 import Solution

MAX_NODES = 10**5


def reference(edges: list[int]) -> int:
    indegrees = [0] * len(edges)
    for neighbor in edges:
        if neighbor != -1:
            indegrees[neighbor] += 1
    removable = [node for node, degree in enumerate(indegrees) if degree == 0]
    while removable:
        neighbor = edges[removable.pop()]
        if neighbor != -1:
            indegrees[neighbor] -= 1
            if indegrees[neighbor] == 0:
                removable.append(neighbor)
    best = -1
    for start, degree in enumerate(indegrees):
        if degree == 0:
            continue
        length = 0
        node = start
        while indegrees[node]:
            indegrees[node] = 0
            length += 1
            node = edges[node]
        best = max(best, length)
    return best


@st.composite
def graphs(draw: st.DrawFn) -> list[int]:
    n = draw(st.integers(2, MAX_NODES))
    encoded = memoryview(draw(st.binary(min_size=0, max_size=4 * n)))
    edges = [-1] * n
    for offset in range(0, len(encoded) - 3, 4):
        node = offset // 4
        neighbor = int.from_bytes(encoded[offset:offset + 4], "little") % n - 1
        if neighbor >= node:
            neighbor += 1
        edges[node] = neighbor
    return edges


@settings(max_examples=100, derandomize=True, deadline=None)
@given(edges=graphs())
@example(edges=[3, 3, 4, 2, 3])
@example(edges=[2, -1, 3, 1])
@example(edges=[-1, -1])
@example(edges=[1, -1])
@example(edges=[1, 0])
@example(edges=[1, 0, 3, 4, 2])
@example(edges=[2, 2, 3, 4, 2])
@example(edges=[-1] * MAX_NODES)
@example(edges=list(range(1, MAX_NODES)) + [-1])
@example(edges=list(range(1, MAX_NODES)) + [0])
@example(edges=list(range(1, MAX_NODES)) + [1])
@example(edges=list(range(1, MAX_NODES)) + [MAX_NODES - 2])
@example(edges=[MAX_NODES - 1] * (MAX_NODES - 1) + [-1])
@example(edges=[1, 0, 3, 4, 2] + [-1] * (MAX_NODES - 5))
def test_longest_cycle_matches_pruned_graph(edges: list[int]) -> None:
    expected = reference(edges)
    assert Solution().longestCycle(edges.copy()) == expected
