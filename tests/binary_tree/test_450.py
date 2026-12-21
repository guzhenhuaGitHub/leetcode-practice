from collections import deque

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.binary_tree.problem_450 import Solution
from libs.binary_tree.tree_node import TreeNode

MAX_NODES = 10**4
MIN_VALUE, MAX_VALUE = -(10**5), 10**5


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
            if position == len(values):
                break
            value = values[position]
            position += 1
            if value is not None:
                child = TreeNode(value)
                setattr(parent, side, child)
                queue.append(child)
    return root


def inorder(root: TreeNode | None) -> list[int]:
    result: list[int] = []
    stack: list[TreeNode] = []
    seen: set[int] = set()
    node = root
    while node is not None or stack:
        while node is not None:
            assert id(node) not in seen, "返回的树存在环或共享节点"
            seen.add(id(node))
            stack.append(node)
            node = node.left
        node = stack.pop()
        result.append(node.val)
        node = node.right
    assert all(a < b for a, b in zip(result, result[1:], strict=False)), "返回的树不是二叉搜索树"
    return result


@st.composite
def cases(draw: st.DrawFn) -> tuple[list[int | None], int]:
    values = sorted(draw(st.lists(
        st.integers(MIN_VALUE, MAX_VALUE), max_size=MAX_NODES, unique=True
    )))
    keys = st.integers(MIN_VALUE, MAX_VALUE)
    key = draw(st.one_of(keys, st.sampled_from(values))) if values else draw(keys)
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
    root = stack[0][1] if stack else None
    pending = deque([root])
    serialized: list[int | None] = []
    while pending:
        node = pending.popleft()
        serialized.append(None if node is None else node.val)
        if node is not None:
            pending.extend((node.left, node.right))
    while serialized and serialized[-1] is None:
        serialized.pop()
    return serialized, key


@settings(max_examples=100, derandomize=True)
@given(case=cases())
@example(case=([5, 3, 6, 2, 4, None, 7], 3))
@example(case=([5, 3, 6, 2, 4, None, 7], 0))
@example(case=([], 0))
@example(case=([MIN_VALUE], MIN_VALUE))
@example(case=([MAX_VALUE], MAX_VALUE))
@example(case=([0], MIN_VALUE))
@example(case=([0], MAX_VALUE))
@example(case=([2, 1], 2))
@example(case=([1, None, 2], 1))
@example(case=([5, 3, 8, 2, 4, 6, 9, None, None, None, None, None, 7], 5))
@example(case=([2, 1, 3], 1))
@example(case=([2, 1, 3], 3))
@example(case=([MIN_VALUE, None, MAX_VALUE], MIN_VALUE))
@example(case=([MAX_VALUE, MIN_VALUE], MAX_VALUE))
@example(case=([0] + [v for i in range(1, MAX_NODES) for v in (None, i)], 0))
@example(case=([0] + [v for i in range(1, MAX_NODES) for v in (-i, None)], 0))
@example(case=([0] + [v for i in range(1, MAX_NODES) for v in (None, i)], MAX_VALUE))
@example(case=([0] + [v for i in range(1, MAX_NODES) for v in (-i, None)], -MAX_NODES + 1))
def test_deletion_preserves_bst_and_remaining_values(case: tuple[list[int | None], int]) -> None:
    values, key = case
    expected = sorted(value for value in values if value is not None and value != key)
    assert inorder(Solution().deleteNode(build_tree(values), key)) == expected
