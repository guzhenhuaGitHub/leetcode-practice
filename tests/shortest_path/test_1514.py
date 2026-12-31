from collections import deque
from math import isqrt

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.shortest_path.problem_1514 import Solution

MAX_N = 10**4
MAX_EDGES = 2 * 10**4
Case = tuple[int, list[list[int]], list[float], int, int]


def reference(case: Case) -> float:
    n, edges, probabilities, start, end = case
    adjacency: list[list[tuple[int, float]]] = [[] for _ in range(n)]
    for (u, v), probability in zip(edges, probabilities, strict=True):
        adjacency[u].append((v, probability))
        adjacency[v].append((u, probability))
    best = [0.0] * n
    best[start] = 1.0
    pending = deque([start])
    queued = {start}
    while pending:
        node = pending.popleft()
        queued.remove(node)
        for neighbor, probability in adjacency[node]:
            candidate = best[node] * probability
            if candidate > best[neighbor]:
                best[neighbor] = candidate
                if neighbor not in queued:
                    pending.append(neighbor)
                    queued.add(neighbor)
    return best[end]


@st.composite
def cases(draw: st.DrawFn, max_n: int = MAX_N) -> Case:
    n = draw(st.integers(2, max_n))
    start = draw(st.integers(0, n - 1))
    offset = draw(st.integers(0, n - 2))
    end = offset + (offset >= start)
    identifiers = draw(st.lists(
        st.integers(0, n * (n - 1) // 2 - 1),
        max_size=min(MAX_EDGES, n * (n - 1) // 2), unique=True,
    ))
    edges = []
    for identifier in identifiers:
        u = (1 + isqrt(1 + 8 * identifier)) // 2
        edges.append([u, identifier - u * (u - 1) // 2])
    probabilities = draw(st.lists(
        st.floats(0, 1, allow_nan=False, allow_infinity=False),
        min_size=len(edges), max_size=len(edges),
    ))
    return n, edges, probabilities, start, end


# 最大规模包含生成器与参考模型，不以单例时限衡量实现性能。
@settings(max_examples=100, derandomize=True, deadline=None)
@given(case=cases())
@example(case=(3, [[0, 1], [1, 2], [0, 2]], [0.5, 0.5, 0.2], 0, 2))
@example(case=(3, [[0, 1], [1, 2], [0, 2]], [0.5, 0.5, 0.3], 0, 2))
@example(case=(3, [[0, 1]], [0.5], 0, 2))
@example(case=(2, [], [], 0, 1))
@example(case=(2, [[0, 1]], [0.0], 1, 0))
@example(case=(2, [[0, 1]], [1.0], 1, 0))
@example(case=(MAX_N, [], [], MAX_N - 1, 0))
@example(case=(MAX_N, [[i, i + 1] for i in range(MAX_N - 1)], [1.0] * (MAX_N - 1), 0, MAX_N - 1))
@example(case=(MAX_N, [[i, i + 1] for i in range(MAX_N - 1)], [0.5] * (MAX_N - 1), MAX_N - 1, 0))
@example(case=(MAX_N, [[0, i] for i in range(1, MAX_N)] + [[1, i] for i in range(2, MAX_N)] + [[2, i] for i in range(3, 6)], [1.0] * MAX_EDGES, MAX_N - 1, 0))
def test_probability_matches_relaxation(case: Case) -> None:
    n, edges, probabilities, start, end = case
    actual = Solution().maxProbability(n, [edge.copy() for edge in edges], probabilities.copy(), start, end)
    assert abs(actual - reference(case)) <= 1e-5


@settings(max_examples=100, derandomize=True)
@given(case=cases(6))
@example(case=(3, [[0, 1], [1, 2], [0, 2]], [0.5, 0.5, 0.2], 0, 2))
@example(case=(3, [[0, 1], [1, 2], [0, 2]], [0.5, 0.5, 0.3], 0, 2))
@example(case=(3, [[0, 1]], [0.5], 0, 2))
@example(case=(2, [], [], 0, 1))
@example(case=(2, [[0, 1]], [0.0], 1, 0))
@example(case=(2, [[0, 1]], [1.0], 1, 0))
def test_reference_matches_simple_paths(case: Case) -> None:
    n, edges, probabilities, start, end = case
    adjacency: list[list[tuple[int, float]]] = [[] for _ in range(n)]
    for (u, v), probability in zip(edges, probabilities, strict=True):
        adjacency[u].append((v, probability))
        adjacency[v].append((u, probability))
    expected = 0.0
    stack = [(start, 1.0, frozenset([start]))]
    while stack:
        node, probability, visited = stack.pop()
        if node == end:
            expected = max(expected, probability)
            continue
        for neighbor, weight in adjacency[node]:
            if neighbor not in visited:
                stack.append((neighbor, probability * weight, visited | {neighbor}))
    assert abs(reference(case) - expected) <= 1e-12
