from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.union_find.problem_1061 import Solution

LETTERS = "abcdefghijklmnopqrstuvwxyz"
MAX_SIZE = 1000


def reference(s1: str, s2: str, base_str: str) -> str:
    graph: dict[str, set[str]] = {letter: set() for letter in LETTERS}
    for a, b in zip(s1, s2, strict=True):
        graph[a].add(b)
        graph[b].add(a)
    replacements: dict[str, str] = {}
    for letter in LETTERS:
        if letter in replacements:
            continue
        component = {letter}
        pending = [letter]
        while pending:
            node = pending.pop()
            for neighbor in graph[node]:
                if neighbor not in component:
                    component.add(neighbor)
                    pending.append(neighbor)
        smallest = min(component)
        for node in component:
            replacements[node] = smallest
    return "".join(replacements[letter] for letter in base_str)


@st.composite
def cases(draw: st.DrawFn) -> tuple[str, str, str]:
    alphabet = draw(st.sampled_from([LETTERS, "az", "abc", "mnop", "z"]))
    s1 = draw(st.text(alphabet=alphabet, min_size=1, max_size=MAX_SIZE))
    s2 = draw(st.text(alphabet=alphabet, min_size=len(s1), max_size=len(s1)))
    base_str = draw(st.text(alphabet=LETTERS, min_size=1, max_size=MAX_SIZE))
    return s1, s2, base_str


@settings(max_examples=100, derandomize=True)
@given(case=cases())
@example(case=("parker", "morris", "parser"))
@example(case=("hello", "world", "hold"))
@example(case=("leetcode", "programs", "sourcecode"))
@example(case=("a", "a", "a"))
@example(case=("z", "z", "z"))
@example(case=("a", "z", "az"))
@example(case=("z", "a", "za"))
@example(case=("b", "c", "a"))
@example(case=("abc", "cde", "eed"))
@example(case=("ba", "cb", "c"))
@example(case=("az", "za", "az"))
@example(case=(LETTERS[:-1], LETTERS[1:], LETTERS))
@example(case=(LETTERS[1:][::-1], LETTERS[:-1][::-1], LETTERS))
@example(case=("a" * MAX_SIZE, "a" * MAX_SIZE, "z"))
@example(case=("a", "a", "z" * MAX_SIZE))
@example(case=("z" * MAX_SIZE, "a" * MAX_SIZE, "z" * MAX_SIZE))
@example(case=((LETTERS * 39)[:MAX_SIZE], (LETTERS * 39)[:MAX_SIZE],
               (LETTERS * 39)[:MAX_SIZE]))
@example(case=((LETTERS * 39)[:MAX_SIZE], ((LETTERS[1:] + LETTERS[0]) * 39)[:MAX_SIZE],
               "z" * MAX_SIZE))
@example(case=("b" * (MAX_SIZE - 1) + "z", "b" * (MAX_SIZE - 1) + "a", "zb"))
def test_smallest_equivalent_string_matches_components(case: tuple[str, str, str]) -> None:
    s1, s2, base_str = case
    assert Solution().smallestEquivalentString(s1, s2, base_str) == reference(s1, s2, base_str)
