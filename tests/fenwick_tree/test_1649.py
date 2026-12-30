from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.fenwick_tree.problem_1649 import Solution

MAX_SIZE = 10**5
MIN_VALUE, MAX_VALUE = 1, 10**5
MOD = 10**9 + 7


def reference(instructions: list[int]) -> int:
    n = len(instructions)
    smaller, greater = [0] * n, [0] * n
    items = list(enumerate(instructions))
    buffer = [(0, 0)] * n
    width = 1
    while width < n:
        for start in range(0, n, 2 * width):
            middle, stop = min(start + width, n), min(start + 2 * width, n)
            below, at_most = start, start
            for position in range(middle, stop):
                index, value = items[position]
                while below < middle and items[below][1] < value:
                    below += 1
                while at_most < middle and items[at_most][1] <= value:
                    at_most += 1
                smaller[index] += below - start
                greater[index] += middle - at_most
            left, right = start, middle
            for position in range(start, stop):
                if right == stop or (left < middle and items[left][1] <= items[right][1]):
                    buffer[position] = items[left]
                    left += 1
                else:
                    buffer[position] = items[right]
                    right += 1
        items, buffer = buffer, items
        width *= 2
    return sum(min(less, more) for less, more in zip(smaller, greater, strict=True)) % MOD


# 最大规模用例包含归并参考模型，不以默认单例时限作为题目性能约束。
@settings(max_examples=100, derandomize=True, deadline=None)
@given(instructions=st.lists(st.integers(MIN_VALUE, MAX_VALUE), min_size=1, max_size=MAX_SIZE))
@example(instructions=[1, 5, 6, 2])
@example(instructions=[1, 2, 3, 6, 5, 4])
@example(instructions=[1, 3, 3, 3, 2, 4, 2, 1, 2])
@example(instructions=[MIN_VALUE])
@example(instructions=[MAX_VALUE])
@example(instructions=[MIN_VALUE, MAX_VALUE])
@example(instructions=[MAX_VALUE, MIN_VALUE])
@example(instructions=[1, 2, 3])
@example(instructions=[3, 2, 1])
@example(instructions=[1, 3, 2])
@example(instructions=[3, 1, 2])
@example(instructions=[2, 2, 1, 3, 2])
@example(instructions=[MIN_VALUE, MIN_VALUE, MAX_VALUE, MAX_VALUE, 2])
@example(instructions=[MIN_VALUE] * MAX_SIZE)
@example(instructions=[MAX_VALUE] * MAX_SIZE)
@example(instructions=list(range(MIN_VALUE, MAX_VALUE + 1)))
@example(instructions=list(range(MAX_VALUE, MIN_VALUE - 1, -1)))
@example(instructions=[MIN_VALUE, MAX_VALUE] * (MAX_SIZE // 2))
@example(instructions=[MIN_VALUE, MAX_VALUE] + [MAX_VALUE // 2] * (MAX_SIZE - 2))
@example(
    instructions=list(range(1, MAX_SIZE // 2 + 1))
    + list(range(MAX_VALUE, MAX_SIZE // 2, -1))
)
@example(
    instructions=[value for i in range(MAX_SIZE // 2) for value in (MIN_VALUE + i, MAX_VALUE - i)]
)
@example(
    instructions=[MIN_VALUE] * (MAX_SIZE // 4)
    + [MAX_VALUE] * (MAX_SIZE // 4)
    + [MAX_VALUE // 2] * (MAX_SIZE // 2)
)
def test_insertion_cost_matches_merge_model(instructions: list[int]) -> None:
    expected = reference(instructions)
    actual = Solution().createSortedArray(instructions.copy())
    assert actual == expected


@settings(max_examples=100, derandomize=True)
@given(instructions=st.lists(st.integers(MIN_VALUE, MAX_VALUE), min_size=1, max_size=16))
@example(instructions=[1, 5, 6, 2])
@example(instructions=[1, 2, 3, 6, 5, 4])
@example(instructions=[1, 3, 3, 3, 2, 4, 2, 1, 2])
@example(instructions=[MIN_VALUE, MIN_VALUE, MAX_VALUE, MAX_VALUE, 2])
@example(instructions=[2, 2, 1, 3, 2])
def test_reference_matches_direct_insertion_cost(instructions: list[int]) -> None:
    expected = 0
    for i, value in enumerate(instructions):
        smaller = sum(instructions[j] < value for j in range(i))
        greater = sum(instructions[j] > value for j in range(i))
        expected += min(smaller, greater)
    assert reference(instructions) == expected % MOD
