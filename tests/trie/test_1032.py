from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.trie.problem_1032 import StreamChecker

alphabet = "abcdefghijklmnopqrstuvwxyz"
word_strategy = st.text(alphabet=alphabet, min_size=1, max_size=200)


@st.composite
def stream_cases(draw: st.DrawFn) -> tuple[list[str], str]:
    words = draw(st.lists(word_strategy, min_size=1, max_size=2000))
    stream = draw(st.text(alphabet=alphabet, min_size=0, max_size=40000))
    if draw(st.booleans()):
        target = draw(st.sampled_from(words))
        prefix = draw(
            st.text(alphabet=alphabet, min_size=0, max_size=40000 - len(target))
        )
        stream = prefix + target
    return words, stream


@settings(max_examples=100, derandomize=True, deadline=None)
@given(case=stream_cases())
@example(case=(["cd", "f", "kl"], "abcdefghijkl"))
@example(case=(["a"], ""))
@example(case=(["a"], "a"))
@example(case=(["z"], "az"))
@example(case=(["aa"], "aaaa"))
@example(case=(["abc", "xyz"], "axyz"))
@example(case=(["ab", "ac"], "abxac"))
@example(case=(["a", "ba", "cba"], "cbacbax"))
@example(case=(["aba", "bab"], "abababa"))
@example(case=(["ab", "ab"], "abab"))
@example(case=(["abc"], "abcx"))
@example(case=(["a" * 200], "a" * 199))
@example(case=(["a" * 200], "a" * 200))
@example(case=(["a" * 199 + "b", "a" * 200], "a" * 200 + "b"))
@example(case=(["a", "b" * 200], "a" * 40000))
@example(case=(["z" * 200] * 2000, "a"))
def test_queries_match_suffix_reference(case: tuple[list[str], str]) -> None:
    words, stream = case
    checkers = [StreamChecker(words.copy()), StreamChecker(words.copy())]
    suffix = ""
    longest = max(map(len, words))
    for letter in stream:
        suffix = (suffix + letter)[-longest:]
        expected = any(suffix.endswith(word) for word in words)
        for checker in checkers:
            assert checker.query(letter) is expected
