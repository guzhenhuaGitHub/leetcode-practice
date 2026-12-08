from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.monotonic_stack.problem_85 import Solution

LIMIT = 200


@st.composite
def matrices(draw: st.DrawFn) -> list[list[str]]:
    rows = draw(st.integers(1, LIMIT))
    cols = draw(st.integers(1, LIMIT))
    # 每行用一个整数编码，避免为最多 40000 个单元逐个生成随机选择。
    row_bits = draw(st.lists(st.integers(0, (1 << cols) - 1), min_size=rows, max_size=rows))
    return [list(f"{bits:0{cols}b}") for bits in row_bits]


def reference(matrix: list[list[str]]) -> int:
    # 枚举行区间，按位交集中的连续 1 给出宽度，独立于柱状图算法。
    row_bits = [int("".join(row), 2) for row in matrix]
    answer = 0
    for top in range(len(matrix)):
        common = row_bits[top]
        for bottom in range(top, len(matrix)):
            common &= row_bits[bottom]
            if not common:
                break
            run, width = common, 0
            while run:
                run &= run << 1
                width += 1
            answer = max(answer, (bottom - top + 1) * width)
    return answer


@settings(max_examples=100, derandomize=True, deadline=None)
@given(matrix=matrices())
@example(matrix=[list("10100"), list("10111"), list("11111"), list("10010")])
@example(matrix=[["0"]])
@example(matrix=[["1"]])
@example(matrix=[["0"] * LIMIT for _ in range(LIMIT)])
@example(matrix=[["1"] * LIMIT for _ in range(LIMIT)])
@example(matrix=[["0"] * LIMIT])
@example(matrix=[["1"] * LIMIT])
@example(matrix=[["0"] for _ in range(LIMIT)])
@example(matrix=[["1"] for _ in range(LIMIT)])
@example(matrix=[[str((row + col) % 2) for col in range(LIMIT)] for row in range(LIMIT)])
@example(matrix=[["1"] * LIMIT for _ in range(LIMIT - 1)] + [["0"] * LIMIT])
@example(matrix=[["1"] * (LIMIT - 1) + ["0"] for _ in range(LIMIT)])
@example(matrix=[list("111"), list("101"), list("111")])
@example(matrix=[list("11011"), list("11011"), list("00000"), list("11111")])
@example(matrix=[list("1000"), list("1100"), list("1110"), list("1111")])
def test_maximal_rectangle_matches_reference(matrix: list[list[str]]) -> None:
    expected = reference(matrix)
    assert Solution().maximalRectangle([row.copy() for row in matrix]) == expected
