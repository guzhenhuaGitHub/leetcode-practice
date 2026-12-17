from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.backtracking.problem_473 import Solution

MAX_VALUE = 10**8


def reference(matchsticks: list[int]) -> bool:
    total = sum(matchsticks)
    if total % 4:
        return False
    side = total // 4
    if max(matchsticks) > side:
        return False
    remainders = [-1] * (1 << len(matchsticks))
    remainders[0] = 0
    for mask, remainder in enumerate(remainders):
        if remainder < 0:
            continue
        for index, length in enumerate(matchsticks):
            bit = 1 << index
            if not mask & bit and remainder + length <= side:
                remainders[mask | bit] = (remainder + length) % side
    return remainders[-1] == 0


@st.composite
def cases(draw: st.DrawFn) -> list[int]:
    if draw(st.booleans()):
        return draw(st.lists(st.integers(1, MAX_VALUE), min_size=1, max_size=15))
    side = draw(st.integers(1, MAX_VALUE))
    sticks: list[int] = []
    for edge in range(4):
        count = draw(st.integers(1, min(4, side, 15 - len(sticks) - (3 - edge))))
        cuts = sorted(
            draw(
                st.lists(
                    st.integers(1, max(1, side - 1)),
                    min_size=count - 1,
                    max_size=count - 1,
                    unique=True,
                )
            )
        )
        positions = [0, *cuts, side]
        sticks.extend(
            right - left
            for left, right in zip(positions[:-1], positions[1:], strict=True)
        )
    offset = draw(st.integers(0, len(sticks) - 1))
    return sticks[offset:] + sticks[:offset]


@settings(max_examples=100, derandomize=True)
@given(matchsticks=cases())
@example(matchsticks=[1, 1, 2, 2, 2])
@example(matchsticks=[3, 3, 3, 3, 4])
@example(matchsticks=[1])
@example(matchsticks=[MAX_VALUE])
@example(matchsticks=[1, 1, 1])
@example(matchsticks=[1, 1, 1, 1])
@example(matchsticks=[MAX_VALUE] * 4)
@example(matchsticks=[MAX_VALUE] * 12)
@example(matchsticks=[MAX_VALUE] * 15)
@example(matchsticks=[1] * 15)
@example(matchsticks=[1] * 14 + [2])
@example(matchsticks=[1, 1, 1, 5])
@example(matchsticks=[2, 2, 2, 2, 2, 2])
@example(matchsticks=[2, 1, 2, 1, 2])
@example(
    matchsticks=[
        7215807,
        6967211,
        5551998,
        6632092,
        2802439,
        821366,
        2465584,
        9415257,
        8663937,
        3976802,
        2850841,
        803069,
        2294462,
        8242205,
        9922998,
    ]
)
def test_square_matches_subset_partition(matchsticks: list[int]) -> None:
    assert Solution().makesquare(matchsticks.copy()) == reference(matchsticks)
