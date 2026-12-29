from heapq import heappop, heappush

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.union_find.problem_2421 import Solution

MAX_NODES = 3 * 10**4
MAX_VALUE = 10**5
Case = tuple[list[int], list[list[int]]]


def reference(vals: list[int], edges: list[list[int]]) -> int:
    graph: list[list[int]] = [[] for _ in vals]
    for u, v in edges:
        graph[u].append(v)
        graph[v].append(u)
    parents = [-1] * len(vals)
    order = [0]
    for node in order:
        for neighbor in graph[node]:
            if neighbor != parents[node]:
                parents[neighbor] = node
                order.append(neighbor)

    counts: list[dict[int, int]] = [{} for _ in vals]
    heaps: list[list[int]] = [[] for _ in vals]
    answer = len(vals)
    for node in reversed(order):
        bag = {vals[node]: 1}
        heap = [vals[node]]
        for child in graph[node]:
            if parents[child] != node:
                continue
            child_bag, child_heap = counts[child], heaps[child]
            # 仅保留从当前节点可达、路径最大值不超过端点值的端点。
            while child_heap and child_heap[0] < vals[node]:
                del child_bag[heappop(child_heap)]
            if len(bag) < len(child_bag):
                bag, child_bag = child_bag, bag
                heap, child_heap = child_heap, heap
            for value, count in child_bag.items():
                previous = bag.get(value, 0)
                answer += previous * count
                if previous == 0:
                    heappush(heap, value)
                bag[value] = previous + count
            counts[child], heaps[child] = {}, []
        counts[node], heaps[node] = bag, heap
    return answer


@st.composite
def cases(draw: st.DrawFn) -> Case:
    vals = draw(st.lists(st.integers(0, MAX_VALUE), min_size=1, max_size=MAX_NODES))
    n = len(vals)
    length = max(n - 2, 0)
    sequence = draw(st.lists(st.integers(0, n - 1), min_size=length, max_size=length))
    degree = [1] * n
    for node in sequence:
        degree[node] += 1
    leaves = [node for node in range(n) if degree[node] == 1]
    edges: list[list[int]] = []
    for node in sequence:
        leaf = heappop(leaves)
        edges.append([leaf, node])
        degree[node] -= 1
        if degree[node] == 1:
            heappush(leaves, node)
    if n > 1:
        edges.append([heappop(leaves), heappop(leaves)])
    if draw(st.booleans()):
        edges.reverse()
    if draw(st.booleans()):
        edges = [[v, u] for u, v in edges]
    return vals, edges


# 最大规模用例包含参考模型与输入复制，不以默认单例时限作为题目性能约束。
@settings(max_examples=100, derandomize=True, deadline=None)
@given(case=cases())
@example(case=([1, 3, 2, 1, 3], [[0, 1], [0, 2], [2, 3], [2, 4]]))
@example(case=([1, 1, 2, 2, 3], [[0, 1], [1, 2], [2, 3], [2, 4]]))
@example(case=([1], []))
@example(case=([0], []))
@example(case=([MAX_VALUE], []))
@example(case=([0, MAX_VALUE, 0], [[0, 1], [1, 2]]))
@example(case=([MAX_VALUE, 0, MAX_VALUE], [[0, 1], [1, 2]]))
@example(case=([2, 2, 2], [[0, 1], [1, 2]]))
@example(case=([1, 2, 2, 1], [[0, 1], [1, 2], [2, 3]]))
@example(case=([2, 1, 2, 1, 2], [[0, 1], [0, 2], [0, 3], [0, 4]]))
@example(case=([1, 1, 1, 1], [[3, 0], [3, 1], [3, 2]]))
@example(case=([1, 3, 2, 1, 3], [[4, 2], [3, 2], [2, 0], [1, 0]]))
@example(case=([2, 1, 2, 2, 1, 2], [[0, 1], [1, 2], [0, 3], [3, 4], [4, 5]]))
@example(case=([0, 1, 0, 1, 0, 1], [[i, i + 1] for i in range(5)]))
@example(case=([0] * MAX_NODES, [[i, i + 1] for i in range(MAX_NODES - 1)]))
@example(case=([MAX_VALUE] * MAX_NODES, [[0, i] for i in range(1, MAX_NODES)]))
@example(case=(list(range(MAX_NODES)), [[i, i + 1] for i in range(MAX_NODES - 1)]))
@example(case=(list(range(MAX_NODES - 1, -1, -1)), [[i + 1, i] for i in range(MAX_NODES - 1)]))
@example(case=([0] + [MAX_VALUE] * (MAX_NODES - 1), [[i, 0] for i in range(1, MAX_NODES)]))
@example(case=([MAX_VALUE] + [0] * (MAX_NODES - 1), [[0, i] for i in range(1, MAX_NODES)]))
@example(
    case=([i % 2 * MAX_VALUE for i in range(MAX_NODES)], [[i, i + 1] for i in range(MAX_NODES - 1)])
)
def test_good_paths_match_tree_endpoint_model(case: Case) -> None:
    vals, edges = case
    expected = reference(vals, edges)
    actual = Solution().numberOfGoodPaths(vals.copy(), [edge.copy() for edge in edges])
    assert actual == expected
