from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.union_find.problem_1697 import Solution

MAX_NODES = MAX_EDGES = MAX_QUERIES = 10**5
MAX_WEIGHT = 10**9
Case = tuple[int, list[list[int]], list[list[int]]]


def reference(edge_list: list[list[int]], queries: list[list[int]]) -> list[bool]:
    ordered_edges = sorted(edge_list, key=lambda edge: edge[2])
    owner = {node: node for u, v, _ in edge_list for node in (u, v)}
    members = {node: [node] for node in owner}
    answers = [False] * len(queries)
    cursor = 0
    for index, (u, v, limit) in sorted(enumerate(queries), key=lambda item: item[1][2]):
        while cursor < len(ordered_edges) and ordered_edges[cursor][2] < limit:
            a, b, _ = ordered_edges[cursor]
            group_a, group_b = owner[a], owner[b]
            if group_a != group_b:
                # 只迁移较小分量，每个节点最多修改 O(log V) 次归属，无需父指针。
                if len(members[group_a]) < len(members[group_b]):
                    group_a, group_b = group_b, group_a
                moved = members.pop(group_b)
                for node in moved:
                    owner[node] = group_a
                members[group_a].extend(moved)
            cursor += 1
        answers[index] = u in owner and owner[u] == owner.get(v)
    return answers


@st.composite
def cases(draw: st.DrawFn) -> Case:
    n = draw(st.integers(2, MAX_NODES))
    endpoints = st.tuples(st.integers(0, n - 1), st.integers(0, n - 2))
    raw_edges = draw(
        st.lists(
            st.tuples(endpoints, st.integers(1, MAX_WEIGHT)),
            min_size=1,
            max_size=MAX_EDGES,
        )
    )
    edge_list = [[u, v + (v >= u), weight] for (u, v), weight in raw_edges]
    nodes = sorted({node for u, v, _ in edge_list for node in (u, v)}) if draw(st.booleans()) else range(n)
    query_endpoints = st.tuples(st.integers(0, len(nodes) - 1), st.integers(0, len(nodes) - 2))
    raw_pairs = draw(st.lists(query_endpoints, min_size=1, max_size=MAX_QUERIES))
    query_pairs = [(nodes[u], nodes[v + (v >= u)]) for u, v in raw_pairs]
    limits = draw(
        st.lists(st.integers(1, MAX_WEIGHT), min_size=len(query_pairs), max_size=len(query_pairs))
    )
    queries = [[u, v, limit] for (u, v), limit in zip(query_pairs, limits, strict=True)]
    return n, edge_list, queries


# 完整 10^5 规模边界包含参考模型与输入复制，不把单例默认时限当作性能契约。
@settings(max_examples=100, derandomize=True, deadline=None)
@given(case=cases())
@example(case=(3, [[0, 1, 2], [1, 2, 4], [2, 0, 8], [1, 0, 16]], [[0, 1, 2], [0, 2, 5]]))
@example(case=(5, [[0, 1, 10], [1, 2, 5], [2, 3, 9], [3, 4, 13]], [[0, 4, 14], [1, 4, 13]]))
@example(case=(2, [[0, 1, 1]], [[0, 1, 1]]))
@example(case=(3, [[0, 1, 1], [1, 2, 2]], [[0, 2, 3]]))
@example(case=(2, [[0, 1, 1]], [[0, 1, 1], [0, 1, 2], [1, 0, MAX_WEIGHT]]))
@example(case=(2, [[0, 1, MAX_WEIGHT]], [[0, 1, MAX_WEIGHT], [1, 0, 1]]))
@example(case=(4, [[0, 1, 1], [2, 3, 2]], [[0, 3, MAX_WEIGHT], [3, 2, 3], [1, 0, 2]]))
@example(case=(2, [[0, 1, 8], [1, 0, 2], [0, 1, 4]], [[0, 1, 3], [1, 0, 2], [0, 1, 9], [0, 1, 1]]))
@example(case=(4, [[0, 1, 2], [1, 2, 4], [2, 3, 6], [3, 0, 8]], [[0, 3, 7], [0, 3, 6]]))
@example(case=(4, [[0, 1, 1], [1, 2, 3], [2, 3, 2]], [[0, 3, 3], [3, 0, 4], [0, 2, 3], [0, 1, 3]]))
@example(case=(3, [[1, 2, 4], [0, 1, 2]], [[0, 2, 5], [0, 1, 2], [0, 2, 4], [1, 0, 3], [0, 2, 5]]))
@example(case=(MAX_NODES, [[0, MAX_NODES - 1, MAX_WEIGHT - 1]], [[0, MAX_NODES - 1, MAX_WEIGHT], [MAX_NODES - 1, 0, MAX_WEIGHT], [0, 1, MAX_WEIGHT]]))
@example(case=(2, [[0, 1, 1] for _ in range(MAX_EDGES)], [[0, 1, 2], [1, 0, 1]]))
@example(case=(2, [[0, 1, 1]], [[0, 1, 1 + i % 2] for i in range(MAX_QUERIES)]))
@example(case=(MAX_NODES, [[i, i + 1, 1] for i in range(MAX_NODES - 1)], [[0, MAX_NODES - 1, 2], [0, MAX_NODES - 1, 1], [MAX_NODES - 1, 0, 2]]))
@example(case=(
    MAX_NODES,
    [[i, i + 1, i + 1] for i in range(MAX_NODES - 1)] + [[0, MAX_NODES - 1, MAX_WEIGHT]],
    [[0, i + 1 if i % 2 == 0 else i // 2 + 1, i + 1] for i in range(MAX_QUERIES)],
))
def test_limited_paths_match_filtered_reachability(case: Case) -> None:
    n, edge_list, queries = case
    expected = reference(edge_list, queries)
    actual = Solution().distanceLimitedPathsExist(
        n, [edge.copy() for edge in edge_list], [query.copy() for query in queries]
    )
    assert actual == expected
