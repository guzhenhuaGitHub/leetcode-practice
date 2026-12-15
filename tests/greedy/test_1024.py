from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.greedy.problem_1024 import Solution


def reference_cover(clips: list[list[int]], time: int) -> int:
    # 按整数时刻求覆盖前缀的最少片段数，不采用贪心选择。
    costs = [0] + [101] * time
    for position in range(1, time + 1):
        costs[position] = min(
            (costs[start] + 1 for start, end in clips if start < position <= end),
            default=101,
        )
    return costs[time] if costs[time] <= 100 else -1


@st.composite
def cases(draw: st.DrawFn) -> tuple[list[list[int]], int]:
    size = draw(st.integers(1, 100))
    clips = []
    for _ in range(size):
        start = draw(st.integers(0, 100))
        end = draw(st.integers(start, 100))
        clips.append([start, end])
    return clips, draw(st.integers(1, 100))


@settings(max_examples=100, derandomize=True)
@given(case=cases())
@example(case=([[0, 2], [4, 6], [8, 10], [1, 9], [1, 5], [5, 9]], 10))
@example(case=([[0, 1], [1, 2]], 5))
@example(case=([[0, 1], [6, 8], [0, 2], [5, 6], [0, 4], [0, 3], [6, 7],
                [1, 3], [4, 7], [1, 4], [2, 5], [2, 6], [3, 4], [4, 5],
                [5, 7], [6, 9]], 9))
@example(case=([[0, 0]], 1))
@example(case=([[100, 100]], 100))
@example(case=([[0, 100]], 1))
@example(case=([[0, 100]], 100))
@example(case=([[1, 100]], 100))
@example(case=([[0, 1], [2, 100]], 100))
@example(case=([[0, 1], [1, 100]], 100))
@example(case=([[0, 0], [0, 1], [1, 1]], 1))
@example(case=([[0, 100]] * 100, 100))
@example(case=([[0, 0]] * 100, 100))
@example(case=([[i, i + 1] for i in range(100)], 100))
@example(case=([[i, i + 1] for i in range(99, -1, -1)], 100))
@example(case=([[0, 2], [0, 4], [1, 3], [3, 5]], 5))
@example(case=([[0, 5], [1, 4], [2, 3]], 5))
def test_minimum_clips_match_prefix_model(case: tuple[list[list[int]], int]) -> None:
    clips, time = case
    expected = reference_cover(clips, time)
    assert Solution().videoStitching([clip.copy() for clip in clips], time) == expected
