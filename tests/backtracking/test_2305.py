from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.backtracking.problem_2305 import Solution

MAX_VALUE = 10**5


def reference(cookies: list[int], k: int) -> int:
    size = 1 << len(cookies)
    sums = [0] * size
    for mask in range(1, size):
        bit = mask & -mask
        sums[mask] = sums[mask ^ bit] + cookies[bit.bit_length() - 1]
    best = sums.copy()
    for _ in range(1, k):
        previous = best
        best = previous.copy()
        for mask in range(1, size):
            subset = mask
            while subset:
                best[mask] = min(best[mask], max(sums[subset], previous[mask ^ subset]))
                subset = (subset - 1) & mask
    return best[-1]


@st.composite
def cases(draw: st.DrawFn) -> tuple[list[int], int]:
    values = st.one_of(st.integers(1, MAX_VALUE), st.integers(1, 20))
    cookies = draw(st.lists(values, min_size=2, max_size=8))
    return cookies, draw(st.integers(2, len(cookies)))


@settings(max_examples=100, derandomize=True)
@given(case=cases())
@example(case=([8, 15, 10, 20, 8], 2))
@example(case=([6, 1, 3, 2, 2, 4, 1, 2], 3))
@example(case=([1, 1], 2))
@example(case=([MAX_VALUE, MAX_VALUE], 2))
@example(case=([1, MAX_VALUE], 2))
@example(case=([1] * 8, 2))
@example(case=([1] * 8, 8))
@example(case=([MAX_VALUE] * 8, 2))
@example(case=([MAX_VALUE] * 8, 8))
@example(case=([MAX_VALUE] + [1] * 7, 2))
@example(case=([8, 7, 6, 5, 4], 2))
@example(case=([4, 5, 6, 7, 8], 2))
@example(case=([3, 3, 3, 3, 4, 4], 3))
def test_minimum_unfairness_matches_partition_model(case: tuple[list[int], int]) -> None:
    cookies, k = case
    assert Solution().distributeCookies(cookies.copy(), k) == reference(cookies, k)
