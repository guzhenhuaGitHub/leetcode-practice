from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.backtracking.problem_1593 import Solution


def reference(s: str) -> int:
    best = 1
    for mask in range(1 << (len(s) - 1)):
        cuts = [0] + [i for i in range(1, len(s)) if mask & (1 << (i - 1))] + [len(s)]
        parts = [s[left:right] for left, right in zip(cuts[:-1], cuts[1:], strict=True)]
        if len(parts) == len(set(parts)):
            best = max(best, len(parts))
    return best


@settings(max_examples=100, derandomize=True)
@given(s=st.one_of(
    st.text(alphabet="abcdefghijklmnopqrstuvwxyz", min_size=1, max_size=16),
    st.text(alphabet="ab", min_size=1, max_size=16),
))
@example(s="ababccc")
@example(s="aba")
@example(s="aa")
@example(s="a")
@example(s="z")
@example(s="a" * 16)
@example(s="abcdefghijklmnop")
@example(s="ab" * 8)
@example(s="abcabcabcabcabca")
def test_unique_split_matches_cut_enumeration(s: str) -> None:
    assert Solution().maxUniqueSplit(s) == reference(s)
