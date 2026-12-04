from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.segment_tree.problem_699 import Solution


@st.composite
def square_cases(draw: st.DrawFn) -> list[list[int]]:
    count = draw(st.integers(min_value=1, max_value=1000))
    positions: list[list[int]] = []
    for _ in range(count):
        side = draw(st.integers(min_value=1, max_value=10**6))
        candidates = [1, 10**8]
        if positions:
            previous_left, previous_side = draw(st.sampled_from(positions))
            candidates.extend(
                coordinate
                for coordinate in (
                    previous_left,
                    previous_left + previous_side,
                    previous_left - side,
                    previous_left + previous_side - 1,
                    previous_left - side + 1,
                )
                if 1 <= coordinate <= 10**8
            )
        left = draw(
            st.one_of(
                st.integers(min_value=1, max_value=10**8),
                st.sampled_from(candidates),
            )
        )
        positions.append([left, side])
    return positions


def reference_heights(positions: list[list[int]]) -> list[int]:
    landed: list[tuple[int, int, int]] = []
    result: list[int] = []
    highest = 0
    for left, side in positions:
        right = left + side
        base = max(
            (height for start, end, height in landed if left < end and start < right),
            default=0,
        )
        top = base + side
        landed.append((left, right, top))
        highest = max(highest, top)
        result.append(highest)
    return result


@settings(max_examples=100, derandomize=True, deadline=None)
@given(positions=square_cases())
@example(positions=[[1, 2], [2, 3], [6, 1]])
@example(positions=[[100, 100], [200, 100]])
@example(positions=[[1, 1]])
@example(positions=[[10**8, 10**6]])
@example(positions=[[1, 10**6], [10**8, 1]])
@example(positions=[[1, 1]] * 1000)
@example(positions=[[10**8, 10**6]] * 1000)
@example(positions=[[i + 1, 1] for i in range(1000)])
@example(positions=[[5, 2], [3, 2], [4, 2]])
@example(positions=[[1, 10], [3, 2], [2, 5], [1, 10]])
@example(positions=[[1, 5], [8, 5], [4, 6], [6, 1]])
def test_falling_squares_match_landed_reference(positions: list[list[int]]) -> None:
    expected = reference_heights(positions)
    solution = Solution()
    assert solution.fallingSquares([square.copy() for square in positions]) == expected
    assert solution.fallingSquares([square.copy() for square in positions]) == expected
