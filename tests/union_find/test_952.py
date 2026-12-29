from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.union_find.problem_952 import Solution

MAX_SIZE = 2 * 10**4
MAX_VALUE = 10**5


def reference(nums: list[int]) -> int:
    limit = max(nums)
    smallest = list(range(limit + 1))
    prime = 2
    while prime * prime <= limit:
        if smallest[prime] == prime:
            for multiple in range(prime * prime, limit + 1, prime):
                if smallest[multiple] == multiple:
                    smallest[multiple] = prime
        prime += 1

    factors: list[list[int]] = [[] for _ in nums]
    members: dict[int, list[int]] = {}
    for index, value in enumerate(nums):
        while value > 1:
            factor = smallest[value]
            factors[index].append(factor)
            members.setdefault(factor, []).append(index)
            while value % factor == 0:
                value //= factor

    seen = [False] * len(nums)
    best = 0
    for start in range(len(nums)):
        if seen[start]:
            continue
        seen[start] = True
        pending = [start]
        size = 0
        while pending:
            node = pending.pop()
            size += 1
            for factor in factors[node]:
                for neighbor in members.pop(factor, ()):
                    if not seen[neighbor]:
                        seen[neighbor] = True
                        pending.append(neighbor)
        best = max(best, size)
    return best


nums_strategy = st.lists(st.integers(1, MAX_VALUE), min_size=1, max_size=MAX_SIZE, unique=True)


# 最大规模用例包含参考模型，不以默认单例时限作为题目性能约束。
@settings(max_examples=100, derandomize=True, deadline=None)
@given(nums=nums_strategy)
@example(nums=[4, 6, 15, 35])
@example(nums=[20, 50, 9, 63])
@example(nums=[2, 3, 6, 7, 4, 12, 21, 39])
@example(nums=[1])
@example(nums=[2])
@example(nums=[MAX_VALUE])
@example(nums=[1, 2, 3, 5, 7])
@example(nums=[4, 9, 25, 49])
@example(nums=[6, 35, 10])
@example(nums=[6, 10, 15, 77, 91, 143, 1])
@example(nums=[2**i for i in range(1, 17)] + [3**i for i in range(1, 11)])
@example(nums=[99991, 99999, MAX_VALUE, 1])
@example(nums=list(range(1, MAX_SIZE + 1)))
@example(nums=list(range(2, 2 * MAX_SIZE + 1, 2)))
@example(nums=list(range(MAX_VALUE - MAX_SIZE + 1, MAX_VALUE + 1)))
@example(nums=[1] + list(range(2, 2 * MAX_SIZE, 2)))
def test_largest_component_matches_factor_reachability(nums: list[int]) -> None:
    expected = reference(nums)
    assert Solution().largestComponentSize(nums.copy()) == expected
