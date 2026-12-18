from collections import deque

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.binary_tree.problem_103 import Solution
from libs.binary_tree.tree_node import TreeNode

MAX_NODES = 2000
MIN_VALUE, MAX_VALUE = -100, 100


def build_tree(values: list[int | None]) -> TreeNode | None:
    if not values:
        return None
    assert values[0] is not None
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


def reference(values: list[int | None]) -> list[list[int]]:
    # 用完全二叉树位置表示路径，按深度分组并交替排序。
    levels: dict[int, list[tuple[int, int]]] = {}
    slots = deque([1])
    for value in values:
        slot = slots.popleft()
        if value is not None:
            depth = slot.bit_length() - 1
            levels.setdefault(depth, []).append((slot, value))
            slots.extend((slot * 2, slot * 2 + 1))
    return [
        [value for _, value in sorted(levels[depth], reverse=bool(depth % 2))]
        for depth in sorted(levels)
    ]


@st.composite
def trees(draw: st.DrawFn) -> list[int | None]:
    count = draw(st.integers(0, MAX_NODES))
    if count == 0:
        return []
    available = [1]
    nodes: dict[int, int] = {}
    for _ in range(count):
        index = draw(st.integers(0, len(available) - 1))
        slot = available.pop(index)
        nodes[slot] = draw(st.integers(MIN_VALUE, MAX_VALUE))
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
@example(values=[3, 9, 20, None, None, 15, 7])
@example(values=[1])
@example(values=[])
@example(values=[MIN_VALUE])
@example(values=[MAX_VALUE])
@example(values=[0, MIN_VALUE, MAX_VALUE])
@example(values=[1, 2, 3, 4, 5, 6, 7])
@example(values=[1, None, 2, 3, None, None, 4])
@example(values=[MIN_VALUE] * MAX_NODES)
@example(values=[MAX_VALUE] * MAX_NODES)
@example(values=[index % 201 - 100 for index in range(MAX_NODES)])
@example(values=[0] + [item for _ in range(MAX_NODES - 1) for item in (MIN_VALUE, None)])
@example(values=[0] + [item for _ in range(MAX_NODES - 1) for item in (None, MAX_VALUE)])
def test_zigzag_traversal_matches_path_order(values: list[int | None]) -> None:
    assert Solution().zigzagLevelOrder(build_tree(values)) == reference(values)
