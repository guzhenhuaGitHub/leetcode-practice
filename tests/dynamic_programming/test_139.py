from collections import deque

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.dynamic_programming.problem_139 import Solution

ALPHABET = "abcdefghijklmnopqrstuvwxyz"


def reference(s: str, words: list[str]) -> bool:
    pending = deque([0])
    seen = {0}
    while pending:
        start = pending.popleft()
        for word in words:
            end = start + len(word)
            if s.startswith(word, start):
                if end == len(s):
                    return True
                if end not in seen:
                    seen.add(end)
                    pending.append(end)
    return False


@st.composite
def cases(draw: st.DrawFn) -> tuple[str, list[str]]:
    words = draw(st.lists(st.text(ALPHABET, min_size=1, max_size=20), min_size=1, max_size=1000, unique=True))
    if draw(st.booleans()):
        return draw(st.text(ALPHABET, min_size=1, max_size=300)), words
    parts = [draw(st.sampled_from(words))]
    budget = 300 - len(parts[0])
    while budget and draw(st.booleans()):
        eligible = [word for word in words if len(word) <= budget]
        if not eligible:
            break
        part = draw(st.sampled_from(eligible))
        parts.append(part)
        budget -= len(part)
    return "".join(parts), words


@settings(max_examples=100, derandomize=True)
@given(case=cases())
@example(case=("leetcode", ["leet", "code"]))
@example(case=("applepenapple", ["apple", "pen"]))
@example(case=("catsandog", ["cats", "dog", "sand", "and", "cat"]))
@example(case=("a", ["a"]))
@example(case=("z", ["a"]))
@example(case=("z" * 300, ["z" * 20]))
@example(case=("a" * 299 + "b", ["a", "aa", "aaa"]))
@example(case=("aaaa", ["aaa", "aa"]))
@example(case=("a" * 300, ["a" * 20]))
@example(case=("a", ["a"] + ["b" + format(i, "010b").translate(str.maketrans("01", "cd")) for i in range(999)]))
def test_word_break_matches_reference(case: tuple[str, list[str]]) -> None:
    s, words = case
    assert Solution().wordBreak(s, words.copy()) == reference(s, words)
