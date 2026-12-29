from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.fenwick_tree.problem_3187 import Solution

MAX_SIZE = 10**5
MAX_QUERIES = 10**5
MAX_VALUE = 10**5
Case = tuple[list[int], list[list[int]]]


def reference(nums: list[int], queries: list[list[int]]) -> list[int]:
    values = nums.copy()
    n = len(values)
    width = int(n**0.5)
    peaks = [0] * n
    for i in range(1, n - 1):
        peaks[i] = int(values[i - 1] < values[i] > values[i + 1])
    blocks = [sum(peaks[start : start + width]) for start in range(0, n, width)]
    answer = []
    for kind, left, right in queries:
        if kind == 2:
            values[left] = right
            for i in range(max(1, left - 1), min(n - 1, left + 2)):
                peak = int(values[i - 1] < values[i] > values[i + 1])
                blocks[i // width] += peak - peaks[i]
                peaks[i] = peak
            continue
        start, stop = left + 1, right
        if start >= stop:
            answer.append(0)
            continue
        first, last = (start + width - 1) // width, stop // width
        if first >= last:
            answer.append(sum(peaks[start:stop]))
        else:
            answer.append(
                sum(peaks[start : first * width])
                + sum(blocks[first:last])
                + sum(peaks[last * width : stop])
            )
    return answer


@st.composite
def query_cases(draw: st.DrawFn, n: int) -> list[int]:
    kind = draw(st.integers(1, 2))
    left = draw(st.integers(0, n - 1))
    right = draw(st.integers(left, n - 1) if kind == 1 else st.integers(1, MAX_VALUE))
    return [kind, left, right]


@st.composite
def cases(draw: st.DrawFn) -> Case:
    nums = draw(st.lists(st.integers(1, MAX_VALUE), min_size=3, max_size=MAX_SIZE))
    queries = draw(st.lists(query_cases(len(nums)), min_size=1, max_size=MAX_QUERIES))
    return nums, queries


# 最大规模操作序列包含参考模型，不以默认单例时限作为题目性能约束。
@settings(max_examples=100, derandomize=True, deadline=None)
@given(case=cases())
@example(case=([3, 1, 4, 2, 5], [[2, 3, 4], [1, 0, 4]]))
@example(case=([4, 1, 4, 2, 1, 5], [[2, 2, 4], [1, 0, 2], [1, 0, 4]]))
@example(case=([1, 2, 1], [[1, 0, 2], [1, 0, 1], [1, 1, 2], [1, 1, 1], [1, 0, 0], [1, 2, 2]]))
@example(case=([MAX_VALUE, 1, MAX_VALUE], [[1, 0, 2]]))
@example(case=([1, 1, 1], [[2, 1, MAX_VALUE], [1, 0, 2], [2, 1, 1], [1, 0, 2]]))
@example(
    case=(
        [1, MAX_VALUE, 1],
        [[2, 0, MAX_VALUE], [1, 0, 2], [2, 0, 1], [2, 2, MAX_VALUE], [1, 0, 2], [2, 2, 1], [1, 0, 2]],
    )
)
@example(case=([1, 3, 2, 4, 1], [[1, 0, 4], [1, 1, 3], [2, 2, MAX_VALUE], [1, 0, 4], [2, 2, 1], [1, 0, 4]]))
@example(case=([1, 2, 1], [[2, 1, 2], [2, 1, 2], [1, 0, 2]]))
@example(case=([MAX_VALUE] * 3, [[2, 0, 1], [2, 2, 1], [1, 0, 2]]))
@example(case=([1, 2, 1], [[2, 1, 1]]))
@example(case=([1] * MAX_SIZE, [[1, 0, MAX_SIZE - 1] for _ in range(MAX_QUERIES)]))
@example(case=([1 if i % 2 == 0 else MAX_VALUE for i in range(MAX_SIZE)], [[1, 0, MAX_SIZE - 1]]))
@example(case=(list(range(1, MAX_SIZE + 1)), [[1, 0, MAX_SIZE - 1]]))
@example(case=(list(range(MAX_SIZE, 0, -1)), [[1, 0, MAX_SIZE - 1]]))
@example(
    case=(
        [1] * MAX_SIZE,
        [
            [2, 0, MAX_VALUE],
            [2, MAX_SIZE - 1, MAX_VALUE],
            [1, 0, MAX_SIZE - 1],
            [2, MAX_SIZE - 2, MAX_VALUE],
            [1, MAX_SIZE - 3, MAX_SIZE - 1],
            [2, MAX_SIZE - 1, 1],
            [1, MAX_SIZE - 3, MAX_SIZE - 1],
        ],
    )
)
@example(
    case=(
        [1, 1, 1],
        [[2, 1, MAX_VALUE], [1, 0, 2], [2, 1, 1], [1, 0, 2]] * (MAX_QUERIES // 4),
    )
)
@example(case=([1, MAX_VALUE, 1], [[2, 1, MAX_VALUE] for _ in range(MAX_QUERIES)]))
def test_peak_counts_match_block_model(case: Case) -> None:
    nums, queries = case
    expected = reference(nums, queries)
    actual = Solution().countOfPeaks(nums.copy(), [query.copy() for query in queries])
    assert actual == expected
