from bisect import insort_right

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.heap.problem_295 import MedianFinder

MIN_VALUE, MAX_VALUE = -(10**5), 10**5
MAX_CALLS = 5 * 10**4


@st.composite
def streams(draw: st.DrawFn) -> tuple[list[int], list[int]]:
    nums = draw(
        st.lists(st.integers(MIN_VALUE, MAX_VALUE), min_size=1, max_size=MAX_CALLS)
    )
    budget = MAX_CALLS - len(nums)
    if budget == 0:
        return nums, []
    # 按剩余调用预算生成查询，允许同一次添加后重复查询。
    queries = draw(st.lists(st.integers(0, len(nums) - 1), max_size=budget - 1))
    return nums, sorted([*queries, len(nums) - 1])


@settings(max_examples=100, derandomize=True)
@given(case=streams())
@example(case=([1, 2, 3], [1, 2]))
@example(case=([MIN_VALUE], [0]))
@example(case=([MAX_VALUE], [0]))
@example(case=([MIN_VALUE, MAX_VALUE], [0, 1, 1]))
@example(case=([3, 2, 1, 0, -1], [0, 1, 2, 3, 4]))
@example(case=([-2, -1, 0, 1, 2], [0, 1, 2, 3, 4]))
@example(case=([0] * (MAX_CALLS - 1), [MAX_CALLS - 2]))
@example(case=([0], [0] * (MAX_CALLS - 1)))
@example(case=([MIN_VALUE, MAX_VALUE] * (MAX_CALLS // 4), list(range(MAX_CALLS // 2))))
@example(case=([0] * MAX_CALLS, []))
def test_stream_medians_match_sorted_model(case: tuple[list[int], list[int]]) -> None:
    nums, queries = case
    finder = MedianFinder()
    ordered: list[int] = []
    query = 0
    for index, num in enumerate(nums):
        finder.addNum(num)
        insort_right(ordered, num)
        while query < len(queries) and queries[query] == index:
            middle = len(ordered) // 2
            expected = (
                float(ordered[middle])
                if len(ordered) % 2
                else (ordered[middle - 1] + ordered[middle]) / 2
            )
            assert abs(finder.findMedian() - expected) <= 10**-5
            query += 1
