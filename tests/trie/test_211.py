from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.trie.problem_211 import WordDictionary

words = st.text(alphabet="abcdefghijklmnopqrstuvwxyz", min_size=1, max_size=25)


@st.composite
def patterns(draw: st.DrawFn) -> str:
    word = draw(words)
    positions = draw(
        st.sets(st.integers(min_value=0, max_value=len(word) - 1), max_size=2)
    )
    return "".join(
        "." if index in positions else char for index, char in enumerate(word)
    )


operations = st.lists(
    st.one_of(
        st.tuples(st.just("add"), words),
        st.tuples(st.just("search"), patterns()),
    ),
    min_size=1,
    max_size=40,
)


def matches(pattern: str, word: str) -> bool:
    return len(pattern) == len(word) and all(
        char == "." or char == letter
        for char, letter in zip(pattern, word, strict=True)
    )


@settings(max_examples=100, derandomize=True)
@given(operations)
@example([("search", "."), ("add", "a"), ("search", "a"), ("search", ".a")])
@example([("search", ".")])
@example([("add", "a"), ("search", ".")])
@example([("add", "a"), ("search", "..")])
@example([("add", "aa"), ("search", ".a")])
@example(
    [
        ("add", "apple"),
        ("search", "app"),
        ("add", "app"),
        ("search", "app"),
        ("search", "apple"),
        ("search", "ap."),
    ]
)
@example(
    [
        ("add", "bad"),
        ("add", "dad"),
        ("add", "mad"),
        ("add", "bad"),
        ("search", "pad"),
        ("search", "bad"),
        ("search", ".ad"),
        ("search", "b.."),
        ("search", "..z"),
    ]
)
def test_search_matches_added_words(actions: list[tuple[str, str]]) -> None:
    dictionary = WordDictionary()
    added: set[str] = set()

    for operation, word in actions:
        if operation == "add":
            dictionary.addWord(word)
            added.add(word)
            assert dictionary.search(word) is True
        else:
            expected = any(matches(word, candidate) for candidate in added)
            assert dictionary.search(word) is expected, (word, added)
