from collections import deque

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.binary_tree.problem_129 import Solution
from libs.binary_tree.tree_node import TreeNode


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


def reference(values: list[int | None]) -> int:
    # 按层序记录完整数字字符串，不依赖被测节点或遍历实现。
    assert values[0] is not None
    queue = deque([str(values[0])])
    position = 1
    total = 0
    while queue:
        prefix = queue.popleft()
        children = values[position : position + 2]
        position += 2
        if not any(value is not None for value in children):
            total += int(prefix)
        for value in children:
            if value is not None:
                queue.append(prefix + str(value))
    return total


@st.composite
def trees(draw: st.DrawFn) -> list[int | None]:
    count = draw(st.integers(1, 1000))
    available = [1]
    nodes: dict[int, int] = {}
    for _ in range(count):
        index = draw(st.integers(0, len(available) - 1))
        slot = available.pop(index)
        nodes[slot] = draw(st.integers(0, 9))
        if slot < 512:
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
@example(values=[1, 2, 3])
@example(values=[4, 9, 0, 5, 1])
@example(values=[0])
@example(values=[9])
@example(values=[0, 0, 0])
@example(values=[0, 1, 1])
@example(values=[9] + [item for _ in range(8) for item in (9, None)] + [9])
@example(values=[0] + [item for _ in range(9) for item in (None, 0)])
@example(values=[0] * 1000)
@example(values=[9] * 1000)
def test_leaf_numbers_match_strings(values: list[int | None]) -> None:
    assert Solution().sumNumbers(build_tree(values)) == reference(values)
