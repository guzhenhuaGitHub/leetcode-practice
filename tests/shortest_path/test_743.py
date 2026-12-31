from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.shortest_path.problem_743 import Solution

MAX_N = 100
MAX_EDGES = 6000
MAX_WEIGHT = 100
Case = tuple[list[list[int]], int, int]


def reference(times: list[list[int]], n: int, k: int) -> int:
    distances = [float("inf")] * n
    distances[k - 1] = 0
    for _ in range(n - 1):
        following = distances.copy()
        for u, v, weight in times:
            following[v - 1] = min(following[v - 1], distances[u - 1] + weight)
        if following == distances:
            break
        distances = following
    answer = max(distances)
    return -1 if answer == float("inf") else int(answer)


@st.composite
def cases(draw: st.DrawFn, max_n: int = MAX_N) -> Case:
    n = draw(st.integers(2, max_n))
    k = draw(st.integers(1, n))
    identifiers = draw(
        st.lists(
            st.integers(0, n * (n - 1) - 1),
            min_size=1,
            max_size=min(MAX_EDGES, n * (n - 1)),
            unique=True,
        )
    )
    weights = draw(
        st.lists(st.integers(0, MAX_WEIGHT), min_size=len(identifiers), max_size=len(identifiers))
    )
    times = []
    for identifier, weight in zip(identifiers, weights, strict=True):
        u, offset = divmod(identifier, n - 1)
        v = offset + (offset >= u)
        times.append([u + 1, v + 1, weight])
    return times, n, k


# 最大边数用例包含参考模型，不以默认单例时限衡量实现性能。
@settings(max_examples=100, derandomize=True, deadline=None)
@given(case=cases())
@example(case=([[2, 1, 1], [2, 3, 1], [3, 4, 1]], 4, 2))
@example(case=([[1, 2, 1]], 2, 1))
@example(case=([[1, 2, 1]], 2, 2))
@example(case=([[1, 2, 0]], 2, 1))
@example(case=([[1, 2, MAX_WEIGHT], [2, 1, MAX_WEIGHT]], 2, 2))
@example(case=([[1, 2, 10], [1, 3, 1], [3, 2, 1]], 3, 1))
@example(case=([[1, 2, 0], [2, 3, 0], [3, 1, 0]], 3, 1))
@example(case=([[1, 2, 1]], MAX_N, MAX_N))
@example(case=([[i, i + 1, MAX_WEIGHT] for i in range(MAX_N - 1, 0, -1)], MAX_N, 1))
@example(case=([[i + 1, i, 0] for i in range(1, MAX_N)], MAX_N, MAX_N))
@example(
    case=(
        [[u, v, MAX_WEIGHT] for u in range(1, MAX_N + 1) for v in range(1, MAX_N + 1) if u != v][
            :MAX_EDGES
        ],
        MAX_N,
        1,
    )
)
@example(
    case=(
        [[u, v, 0] for u in range(1, MAX_N + 1) for v in range(1, MAX_N + 1) if u != v][:MAX_EDGES],
        MAX_N,
        MAX_N,
    )
)
@example(
    case=(
        [
            [2, 4, 10],
            [5, 2, 38],
            [3, 4, 33],
            [4, 2, 76],
            [3, 2, 64],
            [1, 5, 54],
            [1, 4, 98],
            [2, 3, 61],
            [2, 1, 0],
            [3, 5, 77],
            [5, 1, 34],
            [3, 1, 79],
            [5, 3, 2],
            [1, 2, 59],
            [4, 3, 46],
            [5, 4, 44],
            [2, 5, 89],
            [4, 5, 21],
            [1, 3, 86],
            [4, 1, 95],
        ],
        5,
        1,
    )
)
def test_network_delay_matches_edge_relaxation(case: Case) -> None:
    times, n, k = case
    expected = reference(times, n, k)
    assert Solution().networkDelayTime([edge.copy() for edge in times], n, k) == expected


@settings(max_examples=100, derandomize=True)
@given(case=cases(6))
@example(case=([[2, 1, 1], [2, 3, 1], [3, 4, 1]], 4, 2))
@example(case=([[1, 2, 1]], 2, 1))
@example(case=([[1, 2, 1]], 2, 2))
@example(case=([[1, 2, 0], [2, 3, 0], [3, 1, 0]], 3, 1))
@example(case=([[1, 2, 10], [1, 3, 1], [3, 2, 1]], 3, 1))
@example(
    case=(
        [
            [2, 4, 10],
            [5, 2, 38],
            [3, 4, 33],
            [4, 2, 76],
            [3, 2, 64],
            [1, 5, 54],
            [1, 4, 98],
            [2, 3, 61],
            [2, 1, 0],
            [3, 5, 77],
            [5, 1, 34],
            [3, 1, 79],
            [5, 3, 2],
            [1, 2, 59],
            [4, 3, 46],
            [5, 4, 44],
            [2, 5, 89],
            [4, 5, 21],
            [1, 3, 86],
            [4, 1, 95],
        ],
        5,
        1,
    )
)
def test_reference_matches_simple_path_enumeration(case: Case) -> None:
    times, n, k = case
    adjacency: list[list[tuple[int, int]]] = [[] for _ in range(n)]
    for u, v, weight in times:
        adjacency[u - 1].append((v - 1, weight))
    distances = [float("inf")] * n
    stack = [(k - 1, 0, frozenset([k - 1]))]
    while stack:
        node, cost, visited = stack.pop()
        distances[node] = min(distances[node], cost)
        for neighbor, weight in adjacency[node]:
            if neighbor not in visited:
                stack.append((neighbor, cost + weight, visited | {neighbor}))
    maximum = max(distances)
    expected = -1 if maximum == float("inf") else int(maximum)
    assert reference(times, n, k) == expected
