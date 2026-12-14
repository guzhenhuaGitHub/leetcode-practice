from bisect import bisect_right
from itertools import combinations_with_replacement

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.greedy.problem_738 import Solution

MAX_N = 10**9
# 正整数不能以 0 开头，非递减数位中也就不能出现 0。
MONOTONE_NUMBERS = sorted(
    [0]
    + [
        int("".join(digits))
        for length in range(1, 10)
        for digits in combinations_with_replacement("123456789", length)
    ]
)


def reference_number(n: int) -> int:
    return MONOTONE_NUMBERS[bisect_right(MONOTONE_NUMBERS, n) - 1]


@settings(max_examples=100, derandomize=True)
@given(n=st.integers(0, MAX_N))
@example(n=0)
@example(n=1)
@example(n=9)
@example(n=10)
@example(n=11)
@example(n=100)
@example(n=120)
@example(n=1234)
@example(n=332)
@example(n=1000)
@example(n=1110)
@example(n=123454321)
@example(n=987654321)
@example(n=999999999)
@example(n=MAX_N)
def test_monotone_digits_match_enumerated_model(n: int) -> None:
    assert Solution().monotoneIncreasingDigits(n) == reference_number(n)
