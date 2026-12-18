from collections import deque

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.binary_tree.problem_199 import Solution
from libs.binary_tree.tree_node import TreeNode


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


def reference(values: list[int | None]) -> list[int]:
    # 层序数组映射为路径；每层选择字典序最大的左右路径。
    if not values:
        return []
    queue = deque([(0, "")])
    visible: dict[int, tuple[str, int]] = {}
    position = 1
    while queue:
        index, path = queue.popleft()
        value = values[index]
        assert value is not None
        depth = len(path)
        if depth not in visible or path > visible[depth][0]:
            visible[depth] = path, value
        for side, child in enumerate(range(position, min(position + 2, len(values)))):
            if values[child] is not None:
                queue.append((child, path + str(side)))
        position += 2
    return [visible[depth][1] for depth in sorted(visible)]


@st.composite
def trees(draw: st.DrawFn) -> list[int | None]:
    count = draw(st.integers(0, 100))
    if count == 0:
        return []
    available = [1]
    nodes: dict[int, int] = {}
    for _ in range(count):
        index = draw(st.integers(0, len(available) - 1))
        slot = available.pop(index)
        nodes[slot] = draw(st.integers(-100, 100))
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
@example(values=[1, 2, 3, None, 5, None, 4])
@example(values=[1, 2, 3, 4, None, None, None, 5])
@example(values=[1, None, 3])
@example(values=[])
@example(values=[-100])
@example(values=[100])
@example(values=[0, -100, 100])
@example(values=[0] * 100)
@example(values=list(range(-100, 0)))
@example(values=list(range(1, 101)))
@example(values=[0] + [item for _ in range(99) for item in (-100, None)])
@example(values=[0] + [item for _ in range(99) for item in (None, 100)])
def test_right_view_matches_path_order(values: list[int | None]) -> None:
    assert Solution().rightSideView(build_tree(values)) == reference(values)
