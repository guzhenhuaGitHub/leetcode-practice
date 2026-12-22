from collections import deque

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.binary_tree.problem_124 import Solution
from libs.binary_tree.tree_node import TreeNode

MAX_NODES = 3 * 10**4
MIN_VALUE, MAX_VALUE = -1000, 1000


def build_tree(values: list[int | None]) -> TreeNode:
    assert values and values[0] is not None
    root = TreeNode(values[0])
    pending = deque([root])
    position = 1
    while pending and position < len(values):
        parent = pending.popleft()
        for side in ("left", "right"):
            if position >= len(values):
                break
            value = values[position]
            position += 1
            if value is not None:
                child = TreeNode(value)
                setattr(parent, side, child)
                pending.append(child)
    return root


def reference(values: list[int | None]) -> int:
    # 从无向树两端逐层剥叶，合并经过相邻节点的最佳路径。
    neighbors: list[list[int]] = [[] for _ in values]
    pending = deque([0])
    position = 1
    while pending and position < len(values):
        parent = pending.popleft()
        for _ in range(2):
            if position >= len(values):
                break
            child = position
            position += 1
            if values[child] is not None:
                neighbors[parent].append(child)
                neighbors[child].append(parent)
                pending.append(child)
    degree = [len(adjacent) for adjacent in neighbors]
    leaves = deque(i for i, value in enumerate(values) if value is not None and degree[i] <= 1)
    arms = [0] * len(values)
    best = MIN_VALUE
    while leaves:
        node = leaves.popleft()
        value = values[node]
        assert value is not None
        best = max(best, value + arms[node])
        adjacent = next((i for i in neighbors[node] if degree[i] >= 0), None)
        degree[node] = -1
        if adjacent is None:
            continue
        adjacent_value = values[adjacent]
        assert adjacent_value is not None
        contribution = max(0, value + arms[node])
        best = max(best, adjacent_value + arms[adjacent] + contribution)
        arms[adjacent] = max(arms[adjacent], contribution)
        degree[adjacent] -= 1
        if degree[adjacent] == 1:
            leaves.append(adjacent)
    return best


@st.composite
def trees(draw: st.DrawFn) -> list[int | None]:
    values = draw(st.lists(st.integers(MIN_VALUE, MAX_VALUE), min_size=1, max_size=MAX_NODES))
    count = len(values)
    priorities = draw(st.lists(st.integers(0, MAX_NODES), min_size=count, max_size=count))
    left: list[int | None] = [None] * count
    right: list[int | None] = [None] * count
    stack: list[int] = []
    for node in range(count):
        previous = None
        while stack and priorities[stack[-1]] > priorities[node]:
            previous = stack.pop()
        if stack:
            right[stack[-1]] = node
        left[node] = previous
        stack.append(node)
    pending: deque[int | None] = deque([stack[0]])
    serialized: list[int | None] = []
    while pending:
        index = pending.popleft()
        if index is None:
            serialized.append(None)
        else:
            serialized.append(values[index])
            pending.extend((left[index], right[index]))
    while serialized[-1] is None:
        serialized.pop()
    return serialized


@settings(max_examples=100, derandomize=True)
@given(values=trees())
@example(values=[1, 2, 3])
@example(values=[-10, 9, 20, None, None, 15, 7])
@example(values=[MIN_VALUE])
@example(values=[MAX_VALUE])
@example(values=[0])
@example(values=[-3, -2, -1])
@example(values=[1, -2, 3])
@example(values=[2, -1, -2])
@example(values=[-1, MAX_VALUE, MAX_VALUE])
@example(values=[MIN_VALUE, MAX_VALUE, MAX_VALUE])
@example(values=[0, 0, 0])
@example(values=[MAX_VALUE] * MAX_NODES)
@example(values=[MIN_VALUE] * MAX_NODES)
@example(values=[0] * MAX_NODES)
@example(values=[MAX_VALUE] + [v for _ in range(MAX_NODES - 1) for v in (MAX_VALUE, None)])
@example(values=[MAX_VALUE] + [v for _ in range(MAX_NODES - 1) for v in (None, MAX_VALUE)])
@example(values=[MIN_VALUE] + [v for _ in range(MAX_NODES - 1) for v in (MIN_VALUE, None)])
@example(values=[0] + [v for _ in range(MAX_NODES - 1) for v in (None, 0)])
def test_maximum_path_sum_matches_leaf_elimination(values: list[int | None]) -> None:
    assert Solution().maxPathSum(build_tree(values)) == reference(values)
