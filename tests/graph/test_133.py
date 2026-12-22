from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.graph.node import Node
from libs.graph.problem_133 import Solution

MAX_NODES = 100


@st.composite
def graphs(draw: st.DrawFn) -> list[list[int]]:
    count = draw(st.integers(0, MAX_NODES))
    if count == 0:
        return []
    adjacent: list[set[int]] = [set() for _ in range(count)]
    for node in range(1, count):
        parent = draw(st.integers(0, node - 1))
        adjacent[node].add(parent + 1)
        adjacent[parent].add(node + 1)
    pairs = [(left, right) for right in range(1, count) for left in range(right)]
    if pairs:
        chosen = draw(st.sets(st.integers(0, len(pairs) - 1), max_size=len(pairs)))
        for index in chosen:
            left, right = pairs[index]
            adjacent[left].add(right + 1)
            adjacent[right].add(left + 1)
    return [sorted(neighbors) for neighbors in adjacent]


@settings(max_examples=100, derandomize=True)
@given(adjacent=graphs())
@example(adjacent=[[2, 4], [1, 3], [2, 4], [1, 3]])
@example(adjacent=[[]])
@example(adjacent=[])
@example(adjacent=[[2], [1]])
@example(adjacent=[[2, 3], [1, 3], [1, 2]])
@example(adjacent=[[3, 2], [3, 1], [2, 1]])
@example(adjacent=[[value for value in (node - 1, node + 1) if 1 <= value <= MAX_NODES] for node in range(1, MAX_NODES + 1)])
@example(adjacent=[list(range(2, MAX_NODES + 1))] + [[1] for _ in range(MAX_NODES - 1)])
@example(adjacent=[[value for value in range(1, MAX_NODES + 1) if value != node] for node in range(1, MAX_NODES + 1)])
@example(adjacent=[[(node - 2) % MAX_NODES + 1, node % MAX_NODES + 1] for node in range(1, MAX_NODES + 1)])
def test_clone_preserves_graph_and_is_independent(adjacent: list[list[int]]) -> None:
    originals = [Node(value + 1) for value in range(len(adjacent))]
    for index, neighbors in enumerate(adjacent):
        originals[index].neighbors = [originals[value - 1] for value in neighbors]
    snapshot = [(node.val, tuple(node.neighbors)) for node in originals]
    result = Solution().cloneGraph(originals[0] if originals else None)
    assert [(node.val, tuple(node.neighbors)) for node in originals] == snapshot
    if not originals:
        assert result is None
        return
    assert result is not None and result.val == 1
    original_nodes = set(originals)
    copies: dict[int, Node] = {}
    pending = [result]
    while pending:
        node = pending.pop()
        assert node not in original_nodes
        assert 1 <= node.val <= len(adjacent)
        if node.val in copies:
            assert copies[node.val] is node
            continue
        copies[node.val] = node
        pending.extend(node.neighbors)
    assert set(copies) == set(range(1, len(adjacent) + 1))
    assert [sorted(neighbor.val for neighbor in copies[value].neighbors) for value in sorted(copies)] == [sorted(neighbors) for neighbors in adjacent]
    for node in copies.values():
        node.neighbors.append(node)
        node.val += MAX_NODES
    assert [(node.val, tuple(node.neighbors)) for node in originals] == snapshot
