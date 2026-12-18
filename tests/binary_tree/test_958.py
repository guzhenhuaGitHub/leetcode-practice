from collections import deque

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.binary_tree.problem_958 import Solution
from libs.binary_tree.tree_node import TreeNode

MAX_NODES = 100
MIN_VALUE, MAX_VALUE = 1, 1000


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
    # 完全二叉树的位置编号恰好覆盖 1 到节点总数。
    slots = deque([1])
    count = 0
    last_slot = 0
    for value in values:
        slot = slots.popleft()
        if value is not None:
            count += 1
            last_slot = max(last_slot, slot)
            slots.extend((slot * 2, slot * 2 + 1))
    return last_slot == count


@st.composite
def trees(draw: st.DrawFn) -> list[int | None]:
    count = draw(st.integers(1, MAX_NODES))
    values = st.integers(MIN_VALUE, MAX_VALUE)
    if draw(st.booleans()):
        return list(draw(st.lists(values, min_size=count, max_size=count)))
    available = [1]
    nodes: dict[int, int] = {}
    for _ in range(count):
        index = draw(st.integers(0, len(available) - 1))
        slot = available.pop(index)
        nodes[slot] = draw(values)
        available.extend((slot * 2, slot * 2 + 1))
    result: list[int | None] = []
    queue = deque([1])
    while queue:
        slot = queue.popleft()
        result.append(nodes.get(slot))
        if slot in nodes:
            queue.extend((slot * 2, slot * 2 + 1))
    while result[-1] is None:
        result.pop()
    return result


@settings(max_examples=100, derandomize=True)
@given(values=trees())
@example(values=[1, 2, 3, 4, 5, 6])
@example(values=[1, 2, 3, 4, 5, None, 7])
@example(values=[MIN_VALUE])
@example(values=[MAX_VALUE])
@example(values=[1, 2])
@example(values=[1, None, 2])
@example(values=[1, 2, 3, 4])
@example(values=[1, 2, 3, None, 5])
@example(values=[1, 2, 3, 4, None, 6])
@example(values=[1, 2, 3, 4, 5, None, 7])
@example(values=[1, 2, 3, 4, 5, 6, 7, 8])
@example(values=[MIN_VALUE] * 63)
@example(values=[MAX_VALUE] * 64)
@example(values=[MIN_VALUE] * MAX_NODES)
@example(values=[MAX_VALUE] * MAX_NODES)
@example(values=list(range(1, MAX_NODES + 1)))
@example(values=[1] + [item for _ in range(MAX_NODES - 1) for item in (1, None)])
@example(values=[1] + [item for _ in range(MAX_NODES - 1) for item in (None, 1000)])
def test_completeness_matches_position_model(values: list[int | None]) -> None:
    assert Solution().isCompleteTree(build_tree(values)) is reference(values)
