from collections import Counter

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.binary_tree.problem_113 import Solution
from libs.binary_tree.tree_node import TreeNode

Record = tuple[int, int, bool]


def build_tree(records: list[Record]) -> TreeNode | None:
    nodes = [TreeNode(value) for value, _, _ in records]
    for index, (_, parent, right) in enumerate(records[1:], 1):
        if right:
            nodes[parent].right = nodes[index]
        else:
            nodes[parent].left = nodes[index]
    return nodes[0] if nodes else None


def reference(records: list[Record], target: int) -> Counter[tuple[int, ...]]:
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
def cases(draw: st.DrawFn) -> tuple[list[Record], int]:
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
    return records, target


@settings(max_examples=100, derandomize=True)
@given(case=cases())
@example(case=([], 0))
@example(case=([], -1000))
@example(case=([], 1000))
@example(case=([(0, -1, False)], 0))
@example(case=([(-1000, -1, False)], -1000))
@example(case=([(1000, -1, False)], 1000))
@example(case=([(1, -1, False), (2, 0, False)], 1))
@example(case=([(1, -1, False), (-1, 0, True)], 0))
@example(case=([(0, -1, False), (0, 0, False), (0, 0, True)], 0))
@example(case=([(1000, -1, False), (-1000, 0, False)], 0))
@example(case=([(0, index - 1, False) for index in range(5000)], 0))
@example(case=([(0, index - 1, True) for index in range(5000)], 1))
@example(case=([(1000, index - 1, False) for index in range(5000)], 1000))
@example(case=([(0, -1, False)] + [(0, (i - 1) // 2, i % 2 == 0) for i in range(1, 5000)], 0))
@example(case=([
    (5, -1, False), (4, 0, False), (8, 0, True), (11, 1, False),
    (13, 2, False), (4, 2, True), (7, 3, False), (2, 3, True),
    (5, 5, False), (1, 5, True),
], 22))
@example(case=([(1, -1, False), (2, 0, False), (3, 0, True)], 5))
@example(case=([(1, -1, False), (2, 0, False)], 0))
def test_root_to_leaf_paths_match_parent_model(case: tuple[list[Record], int]) -> None:
    records, target = case
    result = Solution().pathSum(build_tree(records), target)
    assert Counter(map(tuple, result)) == reference(records, target)
