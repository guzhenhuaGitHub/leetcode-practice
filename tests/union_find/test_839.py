from string import ascii_lowercase

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.union_find.problem_839 import Solution

MAX_WORDS = 300
MAX_LENGTH = 300


def similar(a: str, b: str) -> bool:
    differences: list[tuple[str, str]] = []
    for left, right in zip(a, b, strict=True):
        if left != right:
            differences.append((left, right))
            if len(differences) > 2:
                return False
    return not differences or (
        len(differences) == 2 and differences[0] == differences[1][::-1]
    )


def reference(strs: list[str]) -> int:
    remaining = set(strs)
    groups = 0
    while remaining:
        pending = [remaining.pop()]
        groups += 1
        while pending:
            word = pending.pop()
            neighbors = {other for other in remaining if similar(word, other)}
            remaining.difference_update(neighbors)
            pending.extend(neighbors)
    return groups


@st.composite
def cases(draw: st.DrawFn) -> list[str]:
    word = draw(st.text(ascii_lowercase, min_size=1, max_size=MAX_LENGTH))
    actions = draw(st.lists(st.integers(0, 2), min_size=0, max_size=MAX_WORDS - 1))
    words = [word]
    for action in actions:
        if action == 0:
            words.append(draw(st.permutations(word).map("".join)))
            continue
        previous = words[draw(st.integers(0, len(words) - 1))]
        if action == 1 or len(word) == 1:
            words.append(previous)
            continue
        left = draw(st.integers(0, len(word) - 1))
        right = (left + draw(st.integers(1, len(word) - 1))) % len(word)
        chars = list(previous)
        chars[left], chars[right] = chars[right], chars[left]
        words.append("".join(chars))
    return words


@settings(max_examples=100, derandomize=True)
@given(strs=cases())
@example(strs=["tars", "rats", "arts", "star"])
@example(strs=["omv", "ovm"])
@example(strs=["a"])
@example(strs=["z"])
@example(strs=["ab", "ba"])
@example(strs=["abc", "bca"])
@example(strs=["abc", "bca", "bac"])
@example(strs=["abcd", "badc"])
@example(strs=["abc", "abc", "bac"])
@example(strs=["abcdefgh", "bacdefgh", "bcadefgh", "hgfedcba", "abcdefgh"])
@example(strs=["a"] * MAX_WORDS)
@example(strs=["z" * MAX_LENGTH] * MAX_WORDS)
@example(strs=["a" * i + "b" + "a" * (MAX_LENGTH - i - 1) for i in range(MAX_WORDS)])
@example(strs=["a" * (MAX_LENGTH - 3) + word for word in ("abc", "bca", "cab")])
@example(strs=["a" * (MAX_LENGTH - 1) + "z", "z" + "a" * (MAX_LENGTH - 1)])
@example(strs=[(ascii_lowercase * 12)[:MAX_LENGTH][i:] + (ascii_lowercase * 12)[:MAX_LENGTH][:i] for i in range(MAX_WORDS)])
def test_similar_group_count_matches_reachability(strs: list[str]) -> None:
    assert Solution().numSimilarGroups(strs.copy()) == reference(strs)
