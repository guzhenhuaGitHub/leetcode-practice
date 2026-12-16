from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.dynamic_programming.problem_72 import Solution

MAX_SIZE = 500


def reference(word1: str, word2: str) -> int:
    previous = list(range(len(word2) + 1))
    for i, char1 in enumerate(word1, 1):
        current = [i]
        for j, char2 in enumerate(word2, 1):
            current.append(
                min(
                    previous[j] + 1,
                    current[j - 1] + 1,
                    previous[j - 1] + (char1 != char2),
                )
            )
        previous = current
    return previous[-1]


@st.composite
def cases(draw: st.DrawFn) -> tuple[str, str]:
    characters = st.integers(ord("a"), ord("z"))
    word1 = draw(st.lists(characters, min_size=0, max_size=MAX_SIZE))
    word2 = draw(st.lists(characters, min_size=0, max_size=MAX_SIZE))
    return "".join(map(chr, word1)), "".join(map(chr, word2))


@settings(max_examples=100, derandomize=True)
@given(case=cases())
@example(case=("horse", "ros"))
@example(case=("intention", "execution"))
@example(case=("", ""))
@example(case=("", "a"))
@example(case=("z", ""))
@example(case=("a", "a"))
@example(case=("a", "z"))
@example(case=("", "z" * MAX_SIZE))
@example(case=("a" * MAX_SIZE, ""))
@example(case=("a", "a" * MAX_SIZE))
@example(case=("z" * MAX_SIZE, "z"))
@example(case=("a" * MAX_SIZE, "a" * MAX_SIZE))
@example(case=("z" * MAX_SIZE, "z" * MAX_SIZE))
@example(case=("a" * MAX_SIZE, "z" * MAX_SIZE))
@example(case=("ab" * (MAX_SIZE // 2), "ba" * (MAX_SIZE // 2)))
@example(case=("abc", "abxc"))
@example(case=("abxc", "abc"))
@example(case=("abc", "axc"))
@example(case=("ab", "ba"))
@example(case=("aab", "aba"))
@example(case=("sameprefixabc", "sameprefixxyz"))
def test_edit_distance_matches_reference(case: tuple[str, str]) -> None:
    word1, word2 = case
    assert Solution().minDistance(word1, word2) == reference(word1, word2)
