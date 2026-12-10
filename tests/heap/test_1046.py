from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.heap.problem_1046 import Solution


def reference(stones: list[int]) -> int:
    remaining = stones.copy()
    while len(remaining) > 1:
        remaining.sort()
        heavier = remaining.pop()
        lighter = remaining.pop()
        if heavier != lighter:
            remaining.append(heavier - lighter)
    return remaining[0] if remaining else 0


@settings(max_examples=100, derandomize=True)
@given(stones=st.lists(st.integers(1, 1000), min_size=1, max_size=30))
@example(stones=[2, 7, 4, 1, 8, 1])
@example(stones=[1])
@example(stones=[1000])
@example(stones=[1, 1])
@example(stones=[1, 1000])
@example(stones=[1000, 1000])
@example(stones=[1] * 30)
@example(stones=[1000] * 30)
@example(stones=[1000] + [1] * 29)
@example(stones=[1000, 999, 1])
@example(stones=[1, 2, 3, 4, 5])
@example(stones=[5, 4, 3, 2, 1])
@example(stones=[3, 3, 3])
@example(stones=[10, 6, 4])
@example(stones=[8, 5, 4])
def test_last_stone_weight_matches_reference(stones: list[int]) -> None:
    expected = reference(stones)
    assert Solution().lastStoneWeight(stones) == expected
