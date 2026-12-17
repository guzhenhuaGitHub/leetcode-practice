from collections import Counter

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.backtracking.problem_2597 import Solution


def reference(nums: list[int], k: int) -> int:
    counts = Counter(nums)
    total = 1
    for start in sorted(counts):
        if start - k in counts:
            continue
        absent, present = 1, 0
        value = start
        while value in counts:
            absent, present = absent + present, absent * (2 ** counts[value] - 1)
            value += k
        total *= absent + present
    return total - 1


@settings(max_examples=100, derandomize=True)
@given(nums=st.lists(st.integers(1, 1000), min_size=1, max_size=18), k=st.integers(1, 1000))
@example(nums=[2, 4, 6], k=2)
@example(nums=[1], k=1)
@example(nums=[1000], k=1000)
@example(nums=[1, 1000], k=999)
@example(nums=[1, 1000], k=1000)
@example(nums=[1] * 18, k=1)
@example(nums=[1000] * 18, k=1000)
@example(nums=list(range(1, 19)), k=1)
@example(nums=list(range(1, 19)), k=1000)
@example(nums=[2, 2, 4, 4, 6, 6], k=2)
@example(nums=[6, 2, 4], k=2)
def test_beautiful_subset_count_matches_chains(nums: list[int], k: int) -> None:
    assert Solution().beautifulSubsets(nums.copy(), k) == reference(nums, k)
