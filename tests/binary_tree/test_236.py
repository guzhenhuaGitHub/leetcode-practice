from collections import deque

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.binary_tree.problem_236 import Solution
from libs.binary_tree.tree_node import TreeNode

MAX_NODES = 10**5
MIN_VALUE, MAX_VALUE = -(10**9), 10**9


def build_tree(values: list[int | None]) -> tuple[TreeNode, dict[int, TreeNode]]:
    assert values and values[0] is not None
    root = TreeNode(values[0])
    nodes = {root.val: root}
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
                nodes[value] = child
                pending.append(child)
    return root, nodes


def reference(values: list[int | None], p: int, q: int) -> int:
    parents: dict[int, int | None] = {0: None}
    indices = {value: index for index, value in enumerate(values) if value is not None}
    pending = deque([0])
    position = 1
    while pending and position < len(values):
        parent = pending.popleft()
        for _ in range(2):
            if position >= len(values):
                break
            if values[position] is not None:
                parents[position] = parent
                pending.append(position)
            position += 1
    ancestors: set[int] = set()
    current: int | None = indices[p]
    while current is not None:
        ancestors.add(current)
        current = parents[current]
    current = indices[q]
    while current not in ancestors:
        assert current is not None
        current = parents[current]
    assert current is not None
    value = values[current]
    assert value is not None
    return value


@st.composite
def cases(draw: st.DrawFn) -> tuple[list[int | None], int, int]:
    values = draw(st.lists(
        st.integers(MIN_VALUE, MAX_VALUE), min_size=2, max_size=MAX_NODES, unique=True
    ))
    priorities = draw(st.lists(
        st.integers(0, MAX_NODES), min_size=len(values), max_size=len(values)
    ))
    stack: list[tuple[int, TreeNode]] = []
    for value, priority in zip(values, priorities, strict=True):
        child = TreeNode(value)
        while stack and stack[-1][0] > priority:
            child.left = stack.pop()[1]
        if stack:
            stack[-1][1].right = child
        stack.append((priority, child))
    pending: deque[TreeNode | None] = deque([stack[0][1]])
    serialized: list[int | None] = []
    while pending:
        node = pending.popleft()
        serialized.append(node.val if node is not None else None)
        if node is not None:
            pending.extend((node.left, node.right))
    while serialized[-1] is None:
        serialized.pop()
    p_index = draw(st.integers(0, len(values) - 1))
    q_index = draw(st.integers(0, len(values) - 2))
    q_index += q_index >= p_index
    return serialized, values[p_index], values[q_index]


@settings(max_examples=100, derandomize=True)
@given(case=cases())
@example(case=([3, 5, 1, 6, 2, 0, 8, None, None, 7, 4], 5, 1))
@example(case=([3, 5, 1, 6, 2, 0, 8, None, None, 7, 4], 5, 4))
@example(case=([1, 2], 1, 2))
@example(case=([1, 2], 2, 1))
@example(case=([MIN_VALUE, None, MAX_VALUE], MIN_VALUE, MAX_VALUE))
@example(case=([MAX_VALUE, MIN_VALUE], MIN_VALUE, MAX_VALUE))
@example(case=([0, 1, -1], 1, -1))
@example(case=([0, 5, 1, 6, 2, None, None, None, None, 7, 4], 7, 4))
@example(case=([0, 5, 1, 6, 2, None, None, None, None, 7, 4], 6, 4))
@example(case=([0, None, 1, 2, 3], 2, 3))
@example(case=(list(range(MAX_NODES)), MAX_NODES - 2, MAX_NODES - 1))
@example(case=([0] + [v for i in range(1, MAX_NODES) for v in (i, None)], 0, MAX_NODES - 1))
@example(case=([0] + [v for i in range(1, MAX_NODES) for v in (None, i)], MAX_NODES - 2, MAX_NODES - 1))
def test_ancestor_matches_parent_model(case: tuple[list[int | None], int, int]) -> None:
    values, p, q = case
    root, nodes = build_tree(values)
    expected = nodes[reference(values, p, q)]
    assert Solution().lowestCommonAncestor(root, nodes[p], nodes[q]) is expected
