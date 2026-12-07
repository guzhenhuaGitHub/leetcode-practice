from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.segment_tree.problem_307 import NumArray

Operation = tuple[str, int, int]
Case = tuple[list[int], list[Operation]]
values = st.integers(min_value=-100, max_value=100)


@st.composite
def range_cases(draw: st.DrawFn) -> Case:
    nums = draw(st.lists(values, min_size=1, max_size=30000))
    index = st.integers(min_value=0, max_value=len(nums) - 1)
    updates = st.tuples(st.just("update"), index, values)
    queries = st.tuples(st.just("sumRange"), index, index).map(
        lambda op: (op[0], min(op[1], op[2]), max(op[1], op[2]))
    )
    operations = draw(st.lists(st.one_of(updates, queries), max_size=30000))
    return nums, operations


@settings(max_examples=100, derandomize=True, deadline=None)
@given(case=range_cases())
@example(case=([1, 3, 5], [("sumRange", 0, 2), ("update", 1, 2), ("sumRange", 0, 2)]))
@example(case=([-100], [("sumRange", 0, 0), ("update", 0, 100), ("sumRange", 0, 0)]))
@example(case=([100], [("update", 0, -100), ("sumRange", 0, 0)]))
@example(case=([0], []))
@example(
    case=(
        [2, -2, 3, -3, 4],
        [("sumRange", 1, 3), ("update", 4, -100), ("sumRange", 0, 4)],
    )
)
@example(
    case=(
        [0, 0],
        [
            ("update", 0, 100),
            ("update", 0, 100),
            ("update", 0, -100),
            ("sumRange", 0, 1),
            ("sumRange", 1, 1),
        ],
    )
)
@example(
    case=(
        [-100] * 30000,
        [("sumRange", 0, 29999), ("update", 29999, 100), ("sumRange", 29999, 29999)],
    )
)
@example(case=([100] * 30000, [("update", 0, -100), ("sumRange", 0, 29999)]))
@example(case=([0], [("update", 0, 100), ("sumRange", 0, 0)] * 15000))
def test_operations_match_list_reference(case: Case) -> None:
    nums, operations = case
    reference = nums.copy()
    array = NumArray(nums.copy())
    other = NumArray(nums.copy())
    for operation, first, second in operations:
        if operation == "update":
            reference[first] = second
            assert array.update(first, second) is None
        else:
            assert array.sumRange(first, second) == sum(reference[first : second + 1])
            assert other.sumRange(first, second) == sum(nums[first : second + 1])
