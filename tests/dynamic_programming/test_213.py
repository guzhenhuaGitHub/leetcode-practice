from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.dynamic_programming.problem_213 import Solution


def reference_amount(nums: list[int]) -> int:
    # 枚举首屋是否选择，用末屋选择状态记录每个前缀的最高金额。
    if len(nums) == 1:
        return nums[0]
    best = 0
    for first in (False, True):
        states = {first: nums[0] if first else 0}
        for index, value in enumerate(nums[1:], 1):
            following: dict[bool, int] = {}
            for previous, amount in states.items():
                following[False] = max(following.get(False, 0), amount)
                if not previous and not (first and index == len(nums) - 1):
                    following[True] = max(following.get(True, 0), amount + value)
            states = following
        best = max(best, max(states.values()))
    return best


@settings(max_examples=100, derandomize=True)
@given(nums=st.lists(st.integers(0, 1000), min_size=1, max_size=100))
@example(nums=[2, 3, 2])
@example(nums=[1, 2, 3, 1])
@example(nums=[1, 2, 3])
@example(nums=[0])
@example(nums=[1000])
@example(nums=[1000, 1000])
@example(nums=[1000, 0, 1000])
@example(nums=[0] * 100)
@example(nums=[1000] * 100)
@example(nums=[1000] * 99)
@example(nums=[1000, 0] * 50)
@example(nums=[1000] + [0] * 98 + [1000])
def test_robbery_matches_ring_model(nums: list[int]) -> None:
    assert Solution().rob(nums.copy()) == reference_amount(nums)
