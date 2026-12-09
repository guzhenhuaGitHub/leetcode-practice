from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.sliding_window.problem_1004 import Solution

MAX_SIZE = 10**5


def reference(nums: list[int], k: int) -> int:
    zeros = [index for index, value in enumerate(nums) if value == 0]
    if k >= len(zeros):
        return len(nums)
    boundaries = [-1, *zeros, len(nums)]
    return max(
        boundaries[start + k + 1] - boundaries[start] - 1
        for start in range(len(zeros) - k + 1)
    )


@st.composite
def cases(draw: st.DrawFn) -> tuple[list[int], int]:
    nums = draw(st.lists(st.integers(0, 1), min_size=1, max_size=MAX_SIZE))
    zero_count = nums.count(0)
    k = draw(st.one_of(
        st.integers(0, len(nums)),
        st.sampled_from([
            0, len(nums), zero_count,
            max(0, zero_count - 1), min(len(nums), zero_count + 1),
        ]),
    ))
    return nums, k


@settings(max_examples=100, derandomize=True, deadline=None)
@given(case=cases())
@example(case=([1, 1, 1, 0, 0, 0, 1, 1, 1, 1, 0], 2))
@example(case=([0, 0, 1, 1, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 0, 1, 1, 1, 1], 3))
@example(case=([0], 0))
@example(case=([0], 1))
@example(case=([1], 0))
@example(case=([1], 1))
@example(case=([0] * MAX_SIZE, 0))
@example(case=([0] * MAX_SIZE, MAX_SIZE))
@example(case=([0] * MAX_SIZE, MAX_SIZE - 1))
@example(case=([1] * MAX_SIZE, 0))
@example(case=([1] * MAX_SIZE, MAX_SIZE))
@example(case=([0] + [1] * (MAX_SIZE - 1), 0))
@example(case=([1] * (MAX_SIZE - 1) + [0], 0))
@example(case=([0, 1] * (MAX_SIZE // 2), MAX_SIZE // 2 - 1))
@example(case=([0, 1] * (MAX_SIZE // 2), MAX_SIZE // 2))
@example(case=([0, 0, 1, 1, 1], 1))
@example(case=([1, 1, 1, 0, 0], 1))
@example(case=([1, 0, 1, 0, 1], 1))
@example(case=([1, 0, 1, 0, 1], 2))
@example(case=([1, 0, 1, 0, 1], 3))
@example(case=([1, 1, 0, 0, 0, 1, 1, 1, 1, 0], 1))
def test_longest_ones_matches_reference(case: tuple[list[int], int]) -> None:
    nums, k = case
    assert Solution().longestOnes(nums.copy(), k) == reference(nums, k)
