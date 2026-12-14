from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.heap.problem_502 import Solution

MAX_SIZE = 10**5
MAX_CAPITAL = 10**9
MAX_PROFIT = 10**4


def reference_capital(k: int, w: int, profits: list[int], capital: list[int]) -> int:
    projects = sorted(zip(capital, profits, strict=True))
    counts: dict[int, int] = {}
    available = 0
    index = 0
    # 利润频次与位集合维护候选，不复用被测实现的堆。
    for _ in range(min(k, len(projects))):
        while index < len(projects) and projects[index][0] <= w:
            profit = projects[index][1]
            counts[profit] = counts.get(profit, 0) + 1
            available |= 1 << profit
            index += 1
        if not available:
            break
        profit = available.bit_length() - 1
        w += profit
        counts[profit] -= 1
        if counts[profit] == 0:
            available &= ~(1 << profit)
    return w


@st.composite
def cases(draw: st.DrawFn) -> tuple[int, int, list[int], list[int]]:
    k = draw(st.integers(1, MAX_SIZE))
    w = draw(st.integers(0, MAX_CAPITAL))
    profits = draw(st.lists(st.integers(0, MAX_PROFIT), min_size=1, max_size=MAX_SIZE))
    capital = draw(
        st.lists(st.integers(0, MAX_CAPITAL), min_size=len(profits), max_size=len(profits))
    )
    return k, w, profits, capital


@settings(max_examples=100, derandomize=True)
@given(case=cases())
@example(case=(2, 0, [1, 2, 3], [0, 1, 1]))
@example(case=(3, 0, [1, 2, 3], [0, 1, 2]))
@example(case=(1, 0, [0], [0]))
@example(case=(MAX_SIZE, 0, [1], [0]))
@example(case=(2, 0, [1, MAX_PROFIT], [1, MAX_CAPITAL]))
@example(case=(2, 7, [4, 9], [7, 11]))
@example(case=(2, 0, [1, 5, 20], [0, 0, 5]))
@example(case=(2, 0, [20, 5, 1], [5, 0, 0]))
@example(case=(2, 0, [0, MAX_PROFIT], [0, 1]))
@example(case=(3, 0, [2, 2, 2], [0, 0, 0]))
@example(case=(1, MAX_CAPITAL, [MAX_PROFIT], [MAX_CAPITAL]))
@example(case=(1, 0, [0] * MAX_SIZE, [0] * MAX_SIZE))
@example(
    case=(
        MAX_SIZE,
        MAX_CAPITAL,
        [MAX_PROFIT] * MAX_SIZE,
        [MAX_CAPITAL] * MAX_SIZE,
    )
)
def test_maximized_capital_matches_reference(
    case: tuple[int, int, list[int], list[int]],
) -> None:
    k, w, profits, capital = case
    expected = reference_capital(k, w, profits, capital)
    result = Solution().findMaximizedCapital(k, w, profits.copy(), capital.copy())
    assert result == expected
