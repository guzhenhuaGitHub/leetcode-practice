from collections import deque

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.binary_tree.problem_687 import Solution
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


def reference(values: list[int | None]) -> int:
    # 将同值边组成森林，每个连通分量用两次 BFS 求直径。
    if not values:
        return 0
    adjacency: dict[int, list[int]] = {0: []}
    queue = deque([0])
    position = 1
    while queue:
        parent = queue.popleft()
        for child in range(position, min(position + 2, len(values))):
            if values[child] is not None:
                adjacency[child] = []
                queue.append(child)
                if values[parent] == values[child]:
                    adjacency[parent].append(child)
                    adjacency[child].append(parent)
        position += 2

    unseen = set(adjacency)

    def farthest(start: int) -> tuple[int, int]:
        pending = deque([(start, -1, 0)])
        last, distance = start, 0
        while pending:
            last, parent, distance = pending.popleft()
            unseen.discard(last)
            pending.extend(
                (child, last, distance + 1)
                for child in adjacency[last]
                if child != parent
            )
        return last, distance

    longest = 0
    while unseen:
        endpoint, _ = farthest(next(iter(unseen)))
        _, distance = farthest(endpoint)
        longest = max(longest, distance)
    return longest


@st.composite
def trees(draw: st.DrawFn) -> list[int | None]:
    count = draw(st.integers(0, 10_000))
    if count == 0:
        return []
    shared = draw(st.integers(-1000, 1000))
    uniform = draw(st.booleans())
    available = [(1, 1)]
    nodes: dict[int, int] = {}
    for _ in range(count):
        index = draw(st.integers(0, len(available) - 1))
        slot, depth = available.pop(index)
        nodes[slot] = shared if uniform else draw(st.integers(-1000, 1000))
        if depth < 1000:
            available.extend(((slot * 2, depth + 1), (slot * 2 + 1, depth + 1)))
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
@example(values=[])
@example(values=[-1000])
@example(values=[1000])
@example(values=[5, 4, 5, 1, 1, 5])
@example(values=[1, 4, 5, 4, 4, 5])
@example(values=[0, 0, 0])
@example(values=[0, 1, 1, 1, 1])
@example(values=[0, -1000, 1000])
@example(values=[0] * 10_000)
@example(values=[-1000] * 10_000)
@example(values=[1000] * 10_000)
@example(values=[0] + [item for _ in range(999) for item in (0, None)])
@example(values=[0] + [item for _ in range(999) for item in (None, 0)])
def test_longest_equal_path_matches_forest(values: list[int | None]) -> None:
    assert Solution().longestUnivaluePath(build_tree(values)) == reference(values)
