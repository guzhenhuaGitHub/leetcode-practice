from collections import Counter
from string import ascii_letters

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.sliding_window.problem_76 import Solution

MAX_SIZE = 10**5


def reference(s: str, t: str) -> str:
    required = Counter(t)
    positions: dict[str, list[int]] = {char: [] for char in required}
    missing = len(required)
    best_start, best_length = 0, len(s) + 1
    for end, char in enumerate(s):
        if char not in required:
            continue
        occurrences = positions[char]
        occurrences.append(end)
        if len(occurrences) == required[char]:
            missing -= 1
        if missing:
            continue
        start = min(indices[-required[key]] for key, indices in positions.items())
        if end - start + 1 < best_length:
            best_start, best_length = start, end - start + 1
    return "" if best_length > len(s) else s[best_start:best_start + best_length]


@st.composite
def cases(draw: st.DrawFn) -> tuple[str, str]:
    mode = draw(st.sampled_from(["covered", "missing", "competing"]))
    if mode == "missing":
        absent = draw(st.sampled_from(ascii_letters))
        alphabet = ascii_letters.replace(absent, "")
        s = draw(st.text(alphabet, min_size=1, max_size=MAX_SIZE))
        t = absent + draw(st.text(ascii_letters, max_size=MAX_SIZE - 1))
        return s, t
    if mode == "covered":
        t = draw(st.text(ascii_letters, min_size=1, max_size=MAX_SIZE))
        required = set(t)
        alphabet = "".join(char for char in ascii_letters if char not in required)
        if not alphabet:
            return t, t
        noise = draw(st.text(alphabet, max_size=MAX_SIZE - len(t)))
        split = draw(st.integers(0, len(noise)))
        # 目标字符仅出现在 t 块中，最短覆盖窗口唯一。
        return noise[:split] + t + noise[split:], t

    first = draw(st.sampled_from(ascii_letters))
    second = draw(st.sampled_from(ascii_letters.replace(first, "")))
    separator = draw(st.sampled_from(ascii_letters.replace(first, "").replace(second, "")))
    size = draw(st.integers(2, (MAX_SIZE - 2) // 2))
    first_count = draw(st.integers(1, size - 1))
    first_run, second_run = first * first_count, second * (size - first_count)
    budget = MAX_SIZE - 2 * size
    first_gap = draw(st.integers(1, budget - 1))
    second_gap = draw(st.integers(1, budget - first_gap))
    s = first_run + separator * first_gap + second_run + separator * second_gap
    s += first_run + second_run
    t = second_run + first_run if draw(st.booleans()) else first_run + second_run
    # 前面的候选及跨块窗口含分隔符，只有末尾窗口达到长度 len(t)。
    return s, t


@settings(max_examples=100, derandomize=True, deadline=None)
@given(case=cases())
@example(case=("ADOBECODEBANC", "ABC"))
@example(case=("a", "a"))
@example(case=("a", "aa"))
@example(case=("a", "A"))
@example(case=("A", "a"))
@example(case=("aaab", "aab"))
@example(case=("bbaa", "aba"))
@example(case=("aab", "aaa"))
@example(case=("aAb", "Ab"))
@example(case=("aXbYab", "ba"))
@example(case=("abYbXa", "ab"))
@example(case=(ascii_letters, ascii_letters[::-1]))
@example(case=("A" * MAX_SIZE, "A" * MAX_SIZE))
@example(case=("A" * MAX_SIZE, "a" * MAX_SIZE))
@example(case=("A", "A" * MAX_SIZE))
@example(case=("A" * MAX_SIZE, "B"))
@example(case=("B" + "A" * (MAX_SIZE - 1), "B"))
@example(case=("A" * (MAX_SIZE - 1) + "B", "B"))
@example(case=("B" + "A" * (MAX_SIZE - 2) + "C", "BC"))
@example(case=("A" * (MAX_SIZE - 1) + "B", "A" * MAX_SIZE))
@example(case=("A" * (MAX_SIZE - 1) + "B", "A" * (MAX_SIZE - 1) + "B"))
def test_minimum_window_matches_reference(case: tuple[str, str]) -> None:
    s, t = case
    assert Solution().minWindow(s, t) == reference(s, t)
