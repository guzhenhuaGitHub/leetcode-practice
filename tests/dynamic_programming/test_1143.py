from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.dynamic_programming.problem_1143 import Solution

MAX_SIZE = 1000


def reference(text1: str, text2: str) -> int:
    # 位集合保存每个前缀的最优长度增长位置，独立于逐格 DP。
    masks: dict[str, int] = {}
    for index, char in enumerate(text2):
        masks[char] = masks.get(char, 0) | (1 << index)
    state = 0
    for char in text1:
        candidates = state | masks.get(char, 0)
        state = candidates & ~(candidates - ((state << 1) | 1))
    return state.bit_count()


@st.composite
def cases(draw: st.DrawFn) -> tuple[str, str]:
    characters = st.integers(ord("a"), ord("z"))
    text1 = draw(st.lists(characters, min_size=1, max_size=MAX_SIZE))
    text2 = draw(st.lists(characters, min_size=1, max_size=MAX_SIZE))
    return "".join(map(chr, text1)), "".join(map(chr, text2))


@settings(max_examples=100, derandomize=True)
@given(case=cases())
@example(case=("abcde", "ace"))
@example(case=("abc", "abc"))
@example(case=("abc", "def"))
@example(case=("a", "a"))
@example(case=("z", "z"))
@example(case=("a", "z"))
@example(case=("a", "a" * MAX_SIZE))
@example(case=("z" * MAX_SIZE, "z"))
@example(case=("a", "z" * MAX_SIZE))
@example(case=("a" * MAX_SIZE, "z"))
@example(case=("a" * MAX_SIZE, "a" * MAX_SIZE))
@example(case=("z" * MAX_SIZE, "z" * MAX_SIZE))
@example(case=("a" * MAX_SIZE, "z" * MAX_SIZE))
@example(case=("ab" * (MAX_SIZE // 2), "ba" * (MAX_SIZE // 2)))
@example(case=("a" * 500 + "z" * 500, "z" * 500 + "a" * 500))
@example(case=("abc", "cba"))
@example(case=("aab", "aba"))
def test_lcs_matches_reference(case: tuple[str, str]) -> None:
    text1, text2 = case
    assert Solution().longestCommonSubsequence(text1, text2) == reference(text1, text2)
