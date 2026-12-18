from collections import deque

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.binary_tree.problem_98 import Solution
from libs.binary_tree.tree_node import TreeNode

MAX_NODES = 10**4
MIN_VALUE, MAX_VALUE = -(2**31), 2**31 - 1


def build_tree(values: list[int | None]) -> TreeNode:
    assert values and values[0] is not None
    root = TreeNode(values[0])
    queue = deque([root])
    position = 1
    while queue and position < len(values):
        parent = queue.popleft()
        for side in ("left", "right"):
            if position >= len(values):
                break
            value = values[position]
            position += 1
            if value is not None:
                child = TreeNode(value)
                setattr(parent, side, child)
                queue.append(child)
    return root


def reference(values: list[int | None]) -> bool:
    bounds = deque([(MIN_VALUE - 1, MAX_VALUE + 1)])
    valid = True
    for value in values:
        low, high = bounds.popleft()
        if value is not None:
            valid &= low < value < high
            bounds.extend(((low, value), (value, high)))
    return valid


@st.composite
def trees(draw: st.DrawFn) -> list[int | None]:
    entries = draw(st.lists(
        st.tuples(st.integers(MIN_VALUE, MAX_VALUE), st.integers(0, MAX_NODES)),
        min_size=1, max_size=MAX_NODES,
    ))
    children: list[list[int | None]] = [[None, None] for _ in entries]
    available = [(0, 0), (0, 1)]
    for node in range(1, len(entries)):
        index = entries[node][1] % len(available)
        parent, side = available[index]
        available[index] = available[-1]
        available.pop()
        children[parent][side] = node
        available.extend(((node, 0), (node, 1)))
    values = [value for value, _ in entries]
    if draw(st.booleans()):
        start = draw(st.integers(MIN_VALUE, MAX_VALUE - len(entries) + 1))
        stack: list[int] = []
        current: int | None = 0
        rank = 0
        while current is not None or stack:
            while current is not None:
                stack.append(current)
                current = children[current][0]
            current = stack.pop()
            values[current] = start + rank
            rank += 1
            current = children[current][1]
    queue: deque[int | None] = deque([0])
    result: list[int | None] = []
    while queue:
        queued_node = queue.popleft()
        result.append(None if queued_node is None else values[queued_node])
        if queued_node is not None:
            queue.extend(children[queued_node])
    while result[-1] is None:
        result.pop()
    return result


@settings(max_examples=100, derandomize=True)
@given(values=trees())
@example(values=[2, 1, 3])
@example(values=[5, 1, 4, None, None, 3, 6])
@example(values=[MIN_VALUE])
@example(values=[MAX_VALUE])
@example(values=[0, MIN_VALUE, MAX_VALUE])
@example(values=[1, 1])
@example(values=[1, None, 1])
@example(values=[5, 4, 6, None, None, 3, 7])
@example(values=[5, 2, 8, None, 6])
@example(values=[MIN_VALUE, None, MIN_VALUE + 1])
@example(values=[MAX_VALUE, MAX_VALUE - 1])
@example(values=[0] * MAX_NODES)
@example(values=list(range(MAX_NODES)))
@example(values=[MAX_VALUE] + [v for i in range(1, MAX_NODES) for v in (MAX_VALUE - i, None)])
@example(values=[MIN_VALUE] + [v for i in range(1, MAX_NODES) for v in (None, MIN_VALUE + i)])
def test_bst_matches_ancestor_bounds(values: list[int | None]) -> None:
    assert Solution().isValidBST(build_tree(values)) is reference(values)
