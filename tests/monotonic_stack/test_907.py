from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.monotonic_stack.problem_907 import Solution

LIMIT = 30_000
MOD = 10**9 + 7
BLOCK_SIZE = 200


@st.composite
def arrays(draw: st.DrawFn) -> list[int]:
    size = draw(st.integers(1, LIMIT))
    arr = []
    # 分块用整数编码，保留完整范围而不逐元素消耗随机选择预算。
    for start in range(0, size, BLOCK_SIZE):
        block_size = min(BLOCK_SIZE, size - start)
        packed = draw(st.integers(0, LIMIT**block_size - 1))
        for _ in range(block_size):
            packed, value = divmod(packed, LIMIT)
            arr.append(value + 1)
    return arr


def reference(arr: list[int]) -> int:
    # 按值降序激活位置，合并相邻区间；新增子数组的最小值为当前值。
    lengths = [0] * len(arr)
    total = 0
    for index in sorted(range(len(arr)), key=arr.__getitem__, reverse=True):
        left = lengths[index - 1] if index else 0
        right = lengths[index + 1] if index + 1 < len(arr) else 0
        total += arr[index] * (left + 1) * (right + 1)
        length = left + right + 1
        lengths[index - left] = lengths[index + right] = length
    return total % MOD


@settings(max_examples=100, derandomize=True, deadline=None)
@given(arr=arrays())
@example(arr=[3, 1, 2, 4])
@example(arr=[11, 81, 94, 43, 3])
@example(arr=[1])
@example(arr=[LIMIT])
@example(arr=[1] * LIMIT)
@example(arr=[LIMIT] * LIMIT)
@example(arr=list(range(1, LIMIT + 1)))
@example(arr=list(range(LIMIT, 0, -1)))
@example(arr=[1, LIMIT] * (LIMIT // 2))
@example(arr=[2, 2, 2])
@example(arr=[2, 1, 1, 2])
@example(arr=[1, 3, 3, 1])
@example(arr=[3, 2, 1, 2, 3])
@example(arr=[LIMIT] * 257)
@example(arr=[LIMIT] * 258)
def test_sum_subarray_mins_matches_reference(arr: list[int]) -> None:
    expected = reference(arr)
    actual = Solution().sumSubarrayMins(arr.copy())
    assert actual == expected
