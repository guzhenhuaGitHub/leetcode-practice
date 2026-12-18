from collections import Counter, deque

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.binary_tree.problem_113 import Solution
from libs.binary_tree.tree_node import TreeNode

Record = tuple[int, int, bool]


def build_tree(values: list[int | None]) -> TreeNode | None:
    if not values or values[0] is None:
        return None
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


def reference(values: list[int | None], target: int) -> Counter[tuple[int, ...]]:
    if not values or values[0] is None:
        return Counter()
    records: list[Record] = [(values[0], -1, False)]
    pending = deque([(0, False), (0, True)])
    for value in values[1:]:
        parent, right = pending.popleft()
        if value is not None:
            index = len(records)
            records.append((value, parent, right))
            pending.extend(((index, False), (index, True)))
    parents = {parent for _, parent, _ in records[1:]}
    result: Counter[tuple[int, ...]] = Counter()
    for leaf in range(len(records)):
        if leaf in parents:
            continue
        path = []
        position = leaf
        while position >= 0:
            value, position, _ = records[position]
            path.append(value)
        if sum(path) == target:
            result[tuple(reversed(path))] += 1
    return result


@st.composite
def cases(draw: st.DrawFn) -> tuple[list[int | None], int]:
    values = draw(st.lists(st.integers(-1000, 1000), min_size=0, max_size=5000))
    records: list[Record] = []
    slots = [(0, False), (0, True)]
    if values:
        records.append((values[0], -1, False))
    for index, value in enumerate(values[1:], 1):
        chosen = draw(st.integers(0, len(slots) - 1))
        parent, right = slots[chosen]
        slots[chosen] = slots[-1]
        slots.pop()
        records.append((value, parent, right))
        slots.extend(((index, False), (index, True)))
    target = draw(st.integers(-1000, 1000))
    prefer_match = draw(st.booleans())
    if records and prefer_match:
        parents = {parent for _, parent, _ in records[1:]}
        leaves = [index for index in range(len(records)) if index not in parents]
        position = draw(st.sampled_from(leaves))
        total = 0
        while position >= 0:
            value, position, _ = records[position]
            total += value
        if -1000 <= total <= 1000:
            target = total
    if not records:
        return [], target
    children: dict[tuple[int, bool], int] = {
        (parent, right): index
        for index, (_, parent, right) in enumerate(records[1:], 1)
    }
    queue: deque[int | None] = deque([0])
    level_order: list[int | None] = []
    while queue:
        current = queue.popleft()
        if current is None:
            level_order.append(None)
        else:
            level_order.append(records[current][0])
            queue.extend((children.get((current, False)), children.get((current, True))))
    while level_order[-1] is None:
        level_order.pop()
    return level_order, target


@settings(max_examples=100, derandomize=True)
@given(case=cases())
@example(case=([], 0))
@example(case=([], -1000))
@example(case=([], 1000))
@example(case=([0], 0))
@example(case=([-1000], -1000))
@example(case=([1000], 1000))
@example(case=([1, 2], 1))
@example(case=([1, None, -1], 0))
@example(case=([0, 0, 0], 0))
@example(case=([1000, -1000], 0))
@example(case=([0] + [item for _ in range(4998) for item in (0, None)] + [0], 0))
@example(case=([0] + [item for _ in range(4999) for item in (None, 0)], 1))
@example(case=([1000] + [item for _ in range(4998) for item in (1000, None)] + [1000], 1000))
@example(case=([0] * 5000, 0))
@example(case=([5, 4, 8, 11, None, 13, 4, 7, 2, None, None, 5, 1], 22))
@example(case=([1, 2, 3], 5))
@example(case=([1, 2], 0))
def test_root_to_leaf_paths_match_parent_model(case: tuple[list[int | None], int]) -> None:
    values, target = case
    result = Solution().pathSum(build_tree(values), target)
    assert Counter(map(tuple, result)) == reference(values, target)
