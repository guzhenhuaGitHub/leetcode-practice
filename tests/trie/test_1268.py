from collections import Counter
from itertools import product

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.trie import problem_1268

alphabet = "abcdefghijklmnopqrstuvwxyz"
# shortcut: 随机样例缩小规模；需要压力测试时恢复题目上限，固定样例仍覆盖极限。
MAX_PRODUCTS = 30
MAX_TOTAL_PRODUCT_LENGTH = 300
MAX_SEARCH_WORD_LENGTH = 30
search_words = st.text(alphabet=alphabet, min_size=1, max_size=MAX_SEARCH_WORD_LENGTH)


def minimum_word_budget(count: int, used_lengths: Counter[int], min_size: int) -> int:
    budget = 0
    length = min_size
    while count:
        available = len(alphabet) ** length - used_lengths[length]
        take = min(count, available)
        budget += take * length
        count -= take
        length += 1
    return budget


@st.composite
def unique_budgeted_words(
    draw: st.DrawFn,
    count: int,
    budget: int,
    min_size: int = 1,
    excluded: tuple[str, ...] = (),
) -> list[str]:
    used = set(excluded)
    used_lengths = Counter(map(len, used))
    short_candidates: dict[int, list[str]] = {}
    words: list[str] = []
    for index in range(count):
        slots_left = count - index - 1
        max_size = budget - minimum_word_budget(slots_left, used_lengths, min_size)
        short_lengths = []
        for length in range(min_size, min(2, max_size) + 1):
            if used_lengths[length] == len(alphabet) ** length:
                continue
            used_lengths[length] += 1
            reserve = minimum_word_budget(slots_left, used_lengths, min_size)
            used_lengths[length] -= 1
            if length + reserve <= budget:
                short_lengths.append(length)

        length_strategies = []
        if short_lengths:
            length_strategies.append(st.sampled_from(short_lengths))
        # 三个字母提供 26**3 个候选，多于最多 1000 个产品。
        if max_size >= 3:
            length_strategies.append(st.integers(min_value=3, max_value=max_size))
        length = draw(st.one_of(length_strategies))
        if length < 3:
            if length not in short_candidates:
                short_candidates[length] = [
                    word
                    for chars in product(alphabet, repeat=length)
                    if (word := "".join(chars)) not in used
                ]
            candidates = short_candidates[length]
            word = draw(st.sampled_from(candidates))
            candidates.remove(word)
        else:
            # 扩展可变长度种子，避免超长定长文本超出 Hypothesis 的生成限制。
            word = draw(
                st.text(alphabet=alphabet, min_size=3, max_size=length)
                .map(
                    lambda seed, size=length: (
                        seed * ((size + len(seed) - 1) // len(seed))
                    )[:size]
                )
                .filter(lambda candidate: candidate not in used)
            )
        words.append(word)
        used.add(word)
        used_lengths[length] += 1
        budget -= length
    return words


@st.composite
def budgeted_cases(draw: st.DrawFn) -> tuple[list[str], str]:
    count = draw(st.integers(min_value=1, max_value=MAX_PRODUCTS))
    products = draw(unique_budgeted_words(count, MAX_TOTAL_PRODUCT_LENGTH))
    return products, draw(search_words)


@st.composite
def shared_prefix_cases(draw: st.DrawFn) -> tuple[list[str], str]:
    count = draw(st.integers(min_value=4, max_value=MAX_PRODUCTS))
    endings = draw(st.permutations("abcd"))
    suffix_budget = 4 + minimum_word_budget(count - 4, Counter(map(len, endings)), 0)
    prefix = draw(
        st.text(
            alphabet=alphabet,
            min_size=1,
            max_size=(MAX_TOTAL_PRODUCT_LENGTH - suffix_budget) // count,
        )
    )
    products = [prefix + ending for ending in endings]
    # 预留全部产品的公共前缀，以及四个不同后缀。
    remaining = MAX_TOTAL_PRODUCT_LENGTH - count * len(prefix) - 4
    suffixes = draw(
        unique_budgeted_words(count - 4, remaining, min_size=0, excluded=tuple(endings))
    )
    products.extend(prefix + suffix for suffix in suffixes)

    selected = draw(st.sampled_from(products))
    search_word = draw(
        st.one_of(
            st.just(prefix[:MAX_SEARCH_WORD_LENGTH]),
            st.just(selected[:MAX_SEARCH_WORD_LENGTH]),
            st.just((selected + "z")[:MAX_SEARCH_WORD_LENGTH]),
            search_words,
        )
    )
    return products, search_word


cases = st.one_of(budgeted_cases(), shared_prefix_cases())


def reference_suggestions(products: list[str], search_word: str) -> list[list[str]]:
    suggestions: list[list[str]] = []
    for length in range(1, len(search_word) + 1):
        prefix = search_word[:length]
        matches = [product for product in products if product.startswith(prefix)]
        suggestions.append(sorted(matches)[:3])
    return suggestions


@settings(max_examples=100, derandomize=True)
@given(cases)
@example((["mobile", "mouse", "moneypot", "monitor", "mousepad"], "mouse"))
@example((["havana"], "havana"))
@example((["bags", "baggage", "banner", "box", "cloths"], "bags"))
@example((["havana"], "tatiana"))
@example((["a"], "a"))
@example((["a"], "ab"))
@example((["ab", "a", "abc"], "abc"))
@example((["az", "ac", "ab", "aa"], "a"))
@example((["apple", "apricot", "banana"], "azzz"))
@example((["mzz", "maa", "mab", "mac"], "mz"))
@example((["abc", "xbc"], "bc"))
@example((["a" * 20000], "a"))
@example((["a"], "a" * 1000))
@example(
    (
        [
            alphabet[index // 676]
            + alphabet[(index // 26) % 26]
            + alphabet[index % 26]
            + "a" * 17
            for index in range(1000)
        ],
        "a" * 1000,
    )
)
def test_suggestions_match_reference(case: tuple[list[str], str]) -> None:
    products, search_word = case
    expected = reference_suggestions(products, search_word)
    assert (
        problem_1268.Solution().suggestedProducts(products.copy(), search_word)
        == expected
    )
