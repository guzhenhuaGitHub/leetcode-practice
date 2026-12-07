from collections import Counter, defaultdict

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.trie.problem_1948 import Solution

alphabet = "abcdefghijklmnopqrstuvwxyz"


def folder_name(index: int) -> str:
    chars = []
    while True:
        chars.append(alphabet[index % 26])
        index //= 26
        if not index:
            return "z" + "".join(chars)


@st.composite
def folder_cases(draw: st.DrawFn) -> list[list[str]]:
    count = draw(st.integers(min_value=1, max_value=20_000))
    paths: list[tuple[str, ...]] = []
    costs: list[int] = []
    siblings: dict[tuple[str, ...], set[str]] = defaultdict(set)
    budget = 200_000
    for index in range(count):
        parent_index = draw(st.integers(min_value=-1, max_value=index - 1))
        parent = paths[parent_index] if parent_index >= 0 else ()
        cost = costs[parent_index] if parent_index >= 0 else 0
        available = budget - 10 * (count - index - 1)
        if len(parent) >= 500 or cost + 10 > available:
            parent, cost = (), 0
        name = draw(st.text(alphabet=alphabet, min_size=1, max_size=10))
        if name in siblings[parent]:
            candidate = index
            name = folder_name(candidate)
            while name in siblings[parent]:
                candidate += 1
                name = folder_name(candidate)
        siblings[parent].add(name)
        paths.append((*parent, name))
        costs.append(cost + len(name))
        budget -= costs[-1]
    if draw(st.booleans()):
        paths.reverse()
    return [list(path) for path in paths]


def reference_remaining(paths: list[list[str]]) -> list[tuple[str, ...]]:
    folders = {tuple(path) for path in paths}
    children: dict[tuple[str, ...], list[tuple[str, ...]]] = defaultdict(list)
    for path in folders:
        children[path[:-1]].append(path)
    ids: dict[tuple[str, ...], int] = {}
    structures: dict[tuple[tuple[str, int], ...], int] = {(): 0}
    for path in sorted(folders, key=len, reverse=True):
        shape = tuple(sorted((child[-1], ids[child]) for child in children[path]))
        ids[path] = structures.setdefault(shape, len(structures))
    counts = Counter(ids.values())
    removed: set[tuple[str, ...]] = set()
    remaining = []
    for path in sorted(folders, key=len):
        if path[:-1] in removed or (ids[path] != 0 and counts[ids[path]] > 1):
            removed.add(path)
        else:
            remaining.append(path)
    return sorted(remaining)


@settings(max_examples=100, derandomize=True)
@given(paths=folder_cases())
@example(paths=[["a"]])
@example(paths=[["a"], ["b"]])
@example(paths=[["a"], ["c"], ["d"], ["a", "b"], ["c", "b"], ["d", "a"]])
@example(
    paths=[
        ["a"],
        ["c"],
        ["a", "b"],
        ["c", "b"],
        ["a", "b", "x"],
        ["a", "b", "x", "y"],
        ["w"],
        ["w", "y"],
    ]
)
@example(paths=[["a", "b"], ["c", "d"], ["c"], ["a"]])
@example(
    paths=[
        ["a"],
        ["a", "x"],
        ["a", "x", "y"],
        ["a", "z"],
        ["b"],
        ["b", "x"],
        ["b", "x", "y"],
        ["b", "z"],
    ]
)
@example(
    paths=[
        ["a"],
        ["a", "x"],
        ["a", "x", "y"],
        ["a", "z"],
        ["b"],
        ["b", "x"],
        ["b", "x", "y"],
        ["b", "z"],
        ["b", "w"],
    ]
)
@example(paths=[["a"] * depth for depth in range(1, 501)])
@example(
    paths=[
        ["".join(alphabet[(index // 26**digit) % 26] for digit in range(4)) + "a" * 6]
        for index in range(20_000)
    ]
)
@example(
    paths=[
        ["b"],
        ["b", "d"],
        ["b", "d", "d"],
        ["b", "e"],
        ["c"],
        ["c", "d"],
        ["c", "e"],
        ["c", "e", "d"],
    ]
)
def test_remaining_folders_match_reference(paths: list[list[str]]) -> None:
    expected = reference_remaining(paths)
    actual = Solution().deleteDuplicateFolder([path.copy() for path in paths])
    assert actual is not None
    assert sorted(tuple(path) for path in actual) == expected
