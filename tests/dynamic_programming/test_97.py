from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.dynamic_programming.problem_97 import Solution

MAX_SIZE = 100


def reference(s1: str, s2: str, s3: str) -> bool:
    if len(s1) + len(s2) != len(s3):
        return False
    positions = {(0, 0)}
    for char in s3:
        following = set()
        for i, j in positions:
            if i < len(s1) and s1[i] == char:
                following.add((i + 1, j))
            if j < len(s2) and s2[j] == char:
                following.add((i, j + 1))
        positions = following
    return (len(s1), len(s2)) in positions


@st.composite
def cases(draw: st.DrawFn) -> tuple[str, str, str]:
    characters = st.one_of(
        st.integers(ord("a"), ord("b")),
        st.integers(ord("a"), ord("z")),
    )
    mode = draw(st.sampled_from(("arbitrary", "valid", "suffix_mismatch")))
    s1 = "".join(map(chr, draw(st.lists(
        characters, min_size=int(mode == "suffix_mismatch"), max_size=MAX_SIZE,
    ))))
    s2 = "".join(map(chr, draw(st.lists(characters, max_size=MAX_SIZE))))
    if mode == "arbitrary":
        s3 = "".join(map(chr, draw(st.lists(characters, max_size=2 * MAX_SIZE))))
    else:
        choices = draw(st.lists(st.booleans(), min_size=len(s1) + len(s2), max_size=len(s1) + len(s2)))
        merged = []
        i = j = 0
        for take_first in choices:
            if i < len(s1) and (take_first or j == len(s2)):
                merged.append(s1[i])
                i += 1
            else:
                merged.append(s2[j])
                j += 1
        s3 = "".join(merged)
        if mode == "suffix_mismatch":
            # 只改末字符：保留合法前缀，字符计数变化保证失配。
            replacement = draw(st.integers(1, 25))
            last = chr(ord("a") + (ord(s3[-1]) - ord("a") + replacement) % 26)
            s3 = s3[:-1] + last
    return s1, s2, s3


@settings(max_examples=100, derandomize=True)
@given(case=cases())
@example(case=("aabcc", "dbbca", "aadbbcbcac"))
@example(case=("aabcc", "dbbca", "aadbbbaccc"))
@example(case=("", "", ""))
@example(case=("", "", "a"))
@example(case=("a", "", "a"))
@example(case=("", "z", "z"))
@example(case=("a", "a", "a"))
@example(case=("a", "z", "aza"))
@example(case=("a", "z", "zz"))
@example(case=("ab", "", "ba"))
@example(case=("aa", "ab", "abaa"))
@example(case=("aa", "ab", "aaac"))
@example(case=("a" * MAX_SIZE, "", "a" * MAX_SIZE))
@example(case=("", "z" * MAX_SIZE, "z" * MAX_SIZE))
@example(case=("a" * MAX_SIZE, "z" * MAX_SIZE, "az" * MAX_SIZE))
@example(case=("a" * MAX_SIZE, "a" * MAX_SIZE, "a" * (2 * MAX_SIZE)))
@example(case=("a" * MAX_SIZE, "z" * MAX_SIZE, "za" * (MAX_SIZE - 1) + "zz"))
@example(case=("a" * MAX_SIZE, "z" * MAX_SIZE, ""))
def test_interleave_matches_reference(case: tuple[str, str, str]) -> None:
    s1, s2, s3 = case
    assert Solution().isInterleave(s1, s2, s3) == reference(s1, s2, s3)
