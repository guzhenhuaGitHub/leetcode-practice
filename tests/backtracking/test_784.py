from itertools import product
from string import ascii_letters, digits

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.backtracking.problem_784 import Solution


def reference(s: str) -> set[str]:
    choices = [(char.lower(), char.upper()) if char in ascii_letters else (char,) for char in s]
    return {"".join(chars) for chars in product(*choices)}


@settings(max_examples=100, derandomize=True)
@given(s=st.text(alphabet=ascii_letters + digits, min_size=1, max_size=12))
@example(s="a1b2")
@example(s="3z4")
@example(s="a")
@example(s="Z")
@example(s="0")
@example(s="9")
@example(s="012345678901")
@example(s="abcdefghijkl")
@example(s="ABCDEFGHIJKL")
@example(s="a" * 12)
@example(s="aA0zZ9bB1yY2")
def test_case_permutations_match_product(s: str) -> None:
    result = Solution().letterCasePermutation(s)
    assert set(result) == reference(s)
    assert len(result) == len(set(result))
