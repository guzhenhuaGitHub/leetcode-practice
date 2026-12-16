from itertools import combinations

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.backtracking.problem_1239 import Solution

ALPHABET = "abcdefghijklmnopqrstuvwxyz"


def reference(arr: list[str]) -> int:
    best = 0
    for size in range(len(arr) + 1):
        for selected in combinations(arr, size):
            joined = "".join(selected)
            if len(joined) == len(set(joined)):
                best = max(best, len(joined))
    return best


words = st.one_of(
    st.text(alphabet=ALPHABET, min_size=1, max_size=26),
    st.lists(st.sampled_from(tuple(ALPHABET)), min_size=1, max_size=26, unique=True).map("".join),
    st.text(alphabet="abc", min_size=1, max_size=26),
)


@settings(max_examples=100, derandomize=True)
@given(arr=st.lists(words, min_size=1, max_size=16))
@example(arr=["un", "iq", "ue"])
@example(arr=["cha", "r", "act", "ers"])
@example(arr=[ALPHABET])
@example(arr=["a"])
@example(arr=["a" * 26])
@example(arr=["a"] * 16)
@example(arr=list(ALPHABET[:16]))
@example(arr=[ALPHABET] * 16)
@example(arr=["ab", "bc", "cd"])
@example(arr=["aa", "bb", "cc"])
@example(arr=["ab", "c", "a", "bcd"])
def test_maximum_length_matches_subsets(arr: list[str]) -> None:
    assert Solution().maxLength(arr.copy()) == reference(arr)
