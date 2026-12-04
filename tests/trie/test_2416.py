from collections import Counter

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.trie import problem_2416

alphabet = "abcdefghijklmnopqrstuvwxyz"
words = st.text(alphabet=alphabet, min_size=1, max_size=25)


@st.composite
def shared_prefix_words(draw: st.DrawFn) -> list[str]:
    prefix = draw(st.text(alphabet=alphabet, min_size=1, max_size=8))
    suffixes = draw(
        st.lists(
            st.text(alphabet=alphabet, min_size=0, max_size=12),
            min_size=1,
            max_size=25,
        )
    )
    entries = [prefix + suffix for suffix in suffixes]
    lengths = draw(st.sets(st.integers(min_value=1, max_value=len(prefix))))
    entries.extend(prefix[:length] for length in sorted(lengths))
    entries.extend(draw(st.lists(words, max_size=10)))
    return list(draw(st.permutations(entries)))


def common_prefix_length(left: str, right: str) -> int:
    length = 0
    for first, second in zip(left, right, strict=False):
        if first != second:
            break
        length += 1
    return length


def reference_prefix_scores(entries: list[str]) -> list[int]:
    counts = Counter(entries)
    return [
        sum(
            count * common_prefix_length(word, other) for other, count in counts.items()
        )
        for word in entries
    ]


@settings(max_examples=100, derandomize=True)
@given(st.one_of(st.lists(words, min_size=1, max_size=40), shared_prefix_words()))
@example(["abc", "ab", "bc", "b"])
@example(["abcd"])
@example(["a"])
@example(["a", "b", "c"])
@example(["abc", "abc", "abc"])
@example(["a", "ab", "abc"])
@example(["abc", "ab", "a"])
@example(["ab", "ac", "ad"])
@example(["b", "abc", "ab", "abc"])
@example(["abc", "xbc"])
@example(["a" * 1000])
@example(["a" * 1000, "a" * 999 + "b"])
@example(["a"] * 1000)
def test_prefix_scores_match_reference(entries: list[str]) -> None:
    expected = reference_prefix_scores(entries)
    assert problem_2416.Solution().sumPrefixScores(entries.copy()) == expected
