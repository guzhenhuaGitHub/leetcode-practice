from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.sliding_window.problem_1456 import Solution

MAX_SIZE = 10**5


def reference(s: str, k: int) -> int:
    counts = [0]
    for char in s:
        counts.append(counts[-1] + int(char in "aeiou"))
    return max(counts[end] - counts[end - k] for end in range(k, len(s) + 1))


@st.composite
def windows(draw: st.DrawFn) -> tuple[str, int]:
    s = draw(st.text(alphabet="abcdefghijklmnopqrstuvwxyz", min_size=1, max_size=MAX_SIZE))
    k = draw(st.integers(1, len(s)))
    return s, k


@settings(max_examples=100, derandomize=True, deadline=None)
@given(case=windows())
@example(case=("abciiidef", 3))
@example(case=("aeiou", 2))
@example(case=("leetcode", 3))
@example(case=("rhythms", 4))
@example(case=("tryhard", 4))
@example(case=("a", 1))
@example(case=("z", 1))
@example(case=("a" * MAX_SIZE, 1))
@example(case=("a" * MAX_SIZE, MAX_SIZE))
@example(case=("z" * MAX_SIZE, MAX_SIZE))
@example(case=("z" * (MAX_SIZE - 1) + "a", 1))
@example(case=("a" + "z" * (MAX_SIZE - 1), MAX_SIZE - 1))
@example(case=("az" * (MAX_SIZE // 2), MAX_SIZE - 1))
@example(case=("aaazzz", 3))
@example(case=("zzzaaa", 3))
def test_max_vowels_matches_reference(case: tuple[str, int]) -> None:
    s, k = case
    assert Solution().maxVowels(s, k) == reference(s, k)
