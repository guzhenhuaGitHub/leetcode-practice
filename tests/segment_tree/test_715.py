from bisect import bisect_left

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.segment_tree.problem_715 import RangeModule

Operation = tuple[str, int, int]
LIMIT = 10**9


@st.composite
def range_operations(draw: st.DrawFn) -> list[Operation]:
    endpoints = draw(
        st.lists(st.integers(1, LIMIT), min_size=2, max_size=30, unique=True)
    )
    endpoints.sort()
    operations: list[Operation] = []
    count = draw(st.integers(0, 10000))
    for _ in range(count):
        if draw(st.booleans()):
            first = draw(st.integers(0, len(endpoints) - 2))
            last = draw(st.integers(first + 1, len(endpoints) - 1))
            left, right = endpoints[first], endpoints[last]
        else:
            left = draw(st.integers(1, LIMIT - 1))
            right = draw(st.integers(left + 1, LIMIT))
        action = draw(st.sampled_from(("addRange", "removeRange", "queryRange")))
        operations.append((action, left, right))
    return operations


def reference_queries(operations: list[Operation]) -> list[bool]:
    # 所有操作端点之间的每段实数区间具有相同的覆盖状态。
    endpoints = sorted({x for _, left, right in operations for x in (left, right)})
    covered = bytearray(max(0, len(endpoints) - 1))
    answers: list[bool] = []
    for action, left, right in operations:
        start = bisect_left(endpoints, left)
        end = bisect_left(endpoints, right)
        if action == "queryRange":
            answers.append(all(covered[start:end]))
        else:
            value = action == "addRange"
            covered[start:end] = bytes([value]) * (end - start)
    return answers


@settings(max_examples=100, derandomize=True, deadline=None)
@given(operations=range_operations())
@example(operations=[])
@example(operations=[("queryRange", 1, LIMIT)])
@example(
    operations=[
        ("addRange", 10, 20),
        ("removeRange", 14, 16),
        ("queryRange", 10, 14),
        ("queryRange", 13, 15),
        ("queryRange", 16, 17),
    ]
)
@example(
    operations=[
        ("addRange", 1, 2),
        ("queryRange", 2, 3),
        ("addRange", 2, 3),
        ("queryRange", 1, 3),
        ("removeRange", 2, 3),
        ("queryRange", 1, 2),
        ("queryRange", 1, 3),
    ]
)
@example(
    operations=[
        ("removeRange", 1, LIMIT),
        ("addRange", 1, LIMIT),
        ("addRange", 1, LIMIT),
        ("queryRange", 1, LIMIT),
        ("removeRange", 2, LIMIT - 1),
        ("queryRange", 1, 2),
        ("queryRange", LIMIT - 1, LIMIT),
        ("queryRange", 1, LIMIT),
        ("addRange", 2, LIMIT - 1),
        ("queryRange", 1, LIMIT),
        ("removeRange", 1, LIMIT),
        ("queryRange", 1, LIMIT),
    ]
)
@example(
    operations=[
        ("addRange", 1, LIMIT),
        ("queryRange", 1, LIMIT),
        ("removeRange", 1, LIMIT),
        ("queryRange", 1, LIMIT),
    ]
    * 2500
)
@example(
    operations=[("addRange", 2 * i + 1, 2 * i + 2) for i in range(5000)]
    + [("queryRange", 2 * i + 1, 2 * i + 3) for i in range(5000)]
)
def test_operations_match_compressed_reference(operations: list[Operation]) -> None:
    expected = iter(reference_queries(operations))
    module = RangeModule()
    other = RangeModule()
    for action, left, right in operations:
        if action == "queryRange":
            assert module.queryRange(left, right) == next(expected)
            assert other.queryRange(left, right) is False
        elif action == "addRange":
            module.addRange(left, right)
        else:
            module.removeRange(left, right)
