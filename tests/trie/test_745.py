from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.trie.problem_745 import WordFilter

alphabet = "abcdefghijklmnopqrstuvwxyz"
MAX_WORDS = 10_000
MAX_WORD_LENGTH = 7
MAX_CALLS = 10_000
words = st.text(alphabet=alphabet, min_size=1, max_size=MAX_WORD_LENGTH)


@st.composite
def shared_ends_dictionaries(draw: st.DrawFn) -> list[str]:
    pref = draw(st.text(alphabet=alphabet, min_size=1, max_size=6))
    suff = draw(st.sampled_from(alphabet))
    middles = draw(
        st.lists(
            st.text(alphabet=alphabet, min_size=0, max_size=6 - len(pref)),
            min_size=1,
            max_size=MAX_WORDS,
        )
    )
    return [pref + middle + suff for middle in middles]


@st.composite
def matching_queries(draw: st.DrawFn, dictionary: list[str]) -> tuple[str, str]:
    word = draw(st.sampled_from(dictionary))
    pref_length = draw(st.integers(min_value=1, max_value=len(word)))
    suff_length = draw(st.integers(min_value=1, max_value=len(word)))
    return word[:pref_length], word[-suff_length:]


@st.composite
def cases(draw: st.DrawFn) -> tuple[list[str], list[tuple[str, str]]]:
    dictionary = draw(
        st.one_of(
            st.lists(words, min_size=1, max_size=MAX_WORDS),
            shared_ends_dictionaries(),
        )
    )
    queries = draw(
        st.lists(
            st.one_of(st.tuples(words, words), matching_queries(dictionary)),
            min_size=1,
            max_size=MAX_CALLS,
        )
    )
    return dictionary, queries


def reference_index(dictionary: list[str], pref: str, suff: str) -> int:
    return next(
        (
            index
            for index in range(len(dictionary) - 1, -1, -1)
            if dictionary[index].startswith(pref) and dictionary[index].endswith(suff)
        ),
        -1,
    )


@settings(max_examples=100, derandomize=True)
@given(cases())
@example((["apple"], [("a", "e")]))
@example((["a"], [("a", "a"), ("b", "a"), ("a", "b")]))
@example((["apple", "apply", "apple"], [("app", "e"), ("app", "y"), ("app", "e")]))
@example((["aba", "aca", "ada"], [("a", "a"), ("ab", "a"), ("a", "ca")]))
@example((["ab", "ac", "db"], [("a", "b"), ("a", "c"), ("d", "b"), ("a", "db")]))
@example((["aza", "aaa"], [("a", "a")]))
@example((["abc", "ab", "bc"], [("ab", "bc"), ("abc", "abc"), ("b", "b")]))
@example((["a"], [("a" * 7, "a"), ("a", "a" * 7)]))
@example(
    (
        ["a" * MAX_WORD_LENGTH] * MAX_WORDS,
        [("a" * MAX_WORD_LENGTH, "a" * MAX_WORD_LENGTH), ("z" * 7, "z" * 7)]
        * (MAX_CALLS // 2),
    )
)
def test_filter_matches_reference(
    case: tuple[list[str], list[tuple[str, str]]],
) -> None:
    dictionary, queries = case
    expected = {query: reference_index(dictionary, *query) for query in set(queries)}
    word_filter = WordFilter(dictionary.copy())

    for pref, suff in queries:
        assert word_filter.f(pref, suff) == expected[pref, suff], (pref, suff)
