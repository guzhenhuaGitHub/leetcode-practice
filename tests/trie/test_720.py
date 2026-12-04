from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.trie import problem_720

words = st.text(alphabet="abcdefghijklmnopqrstuvwxyz", min_size=1, max_size=30)


@st.composite
def dictionaries(draw: st.DrawFn) -> list[str]:
    entries = draw(st.lists(words, min_size=1, max_size=40))
    seeds = draw(st.lists(words, min_size=1, max_size=2))
    for seed in seeds:
        if draw(st.booleans()):
            lengths = set(range(1, len(seed) + 1))
        else:
            lengths = draw(st.sets(st.integers(min_value=1, max_value=len(seed))))
        entries.extend(seed[:length] for length in sorted(lengths))
    return list(draw(st.permutations(entries)))


def reference_longest_word(entries: list[str]) -> str:
    vocabulary = set(entries)
    candidates = (
        word
        for word in vocabulary
        if all(word[:length] in vocabulary for length in range(1, len(word)))
    )
    return min(candidates, key=lambda word: (-len(word), word), default="")


@settings(max_examples=100, derandomize=True)
@given(st.one_of(st.lists(words, min_size=1, max_size=40), dictionaries()))
@example(["w", "wo", "wor", "worl", "world"])
@example(["a", "banana", "app", "appl", "ap", "apply", "apple"])
@example(["world", "worl", "wor", "wo", "w"])
@example(["banana"])
@example(["a"])
@example(["z", "b", "a"])
@example(["a", "ab", "abcd"])
@example(["a", "abc", "abcd"])
@example(["ab", "abc", "abcd"])
@example(["a", "at", "ate", "b", "ba", "ban", "bana"])
@example(["b", "ba", "ban", "a", "ap", "app"])
@example(["a", "ap", "app", "app", "ap", "a"])
@example(["a" * length for length in range(1, 31)])
@example(["a"] * 1000)
def test_longest_word_matches_reference(entries: list[str]) -> None:
    expected = reference_longest_word(entries)
    assert problem_720.Solution().longestWord(entries.copy()) == expected
