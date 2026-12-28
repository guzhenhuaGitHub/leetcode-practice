from fractions import Fraction
from math import isclose
from string import ascii_lowercase, digits

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.union_find.problem_399 import Solution

MAX_EQUATIONS = MAX_QUERIES = 20
# 最多 20 条边，双向路径乘积限制在约 1e-240 到 1e240，避免 float 下溢或溢出。
MIN_VALUE, MAX_VALUE = 1e-12, 20.0
Case = tuple[list[list[str]], list[float], list[list[str]]]


def reference(equations: list[list[str]], values: list[float], queries: list[list[str]]) -> list[float]:
    graph: dict[str, dict[str, Fraction]] = {}
    for (a, b), value in zip(equations, values, strict=True):
        ratio = Fraction(value)
        graph.setdefault(a, {})[b] = ratio
        graph.setdefault(b, {})[a] = 1 / ratio
    results = []
    for a, b in queries:
        result = -1.0
        if a in graph and b in graph:
            visited = {a}
            pending = [(a, Fraction(1))]
            while pending:
                node, ratio = pending.pop()
                if node == b:
                    result = float(ratio)
                    break
                for neighbor, weight in graph[node].items():
                    if neighbor not in visited:
                        visited.add(neighbor)
                        pending.append((neighbor, ratio * weight))
        results.append(result)
    return results


@st.composite
def cases(draw: st.DrawFn) -> Case:
    count = draw(st.integers(1, MAX_EQUATIONS))
    names = draw(st.lists(st.text(ascii_lowercase + digits, min_size=1, max_size=5), min_size=2 * count + 2, max_size=2 * count + 2, unique=True))
    equations: list[list[str]] = []
    if draw(st.booleans()):
        used = 0
        values = draw(st.lists(st.floats(MIN_VALUE, MAX_VALUE, allow_nan=False, allow_infinity=False), min_size=count, max_size=count))
        for _ in range(count):
            if used and draw(st.booleans()):
                a, b = draw(st.integers(0, used - 1)), used
                used += 1
            else:
                a, b = used, used + 1
                used += 2
            equations.append([names[a], names[b]] if draw(st.booleans()) else [names[b], names[a]])
    else:
        size = draw(st.integers(1, 2 * count))
        powers = draw(st.lists(st.integers(0, 4), min_size=size, max_size=size))
        endpoints = draw(st.lists(st.tuples(st.integers(0, size - 1), st.integers(0, size - 1)), min_size=count, max_size=count))
        equations = [[names[a], names[b]] for a, b in endpoints]
        values = [2.0 ** (powers[a] - powers[b]) for a, b in endpoints]
    queries = draw(st.lists(st.tuples(st.sampled_from(names), st.sampled_from(names)), min_size=1, max_size=MAX_QUERIES))
    return equations, values, [list(query) for query in queries]


@settings(max_examples=100, derandomize=True)
@given(case=cases())
@example(case=([["a", "b"], ["b", "c"]], [2.0, 3.0], [["a", "c"], ["b", "a"], ["a", "e"], ["a", "a"], ["x", "x"]]))
@example(case=([["a", "b"], ["b", "c"], ["bc", "cd"]], [1.5, 2.5, 5.0], [["a", "c"], ["c", "b"], ["bc", "cd"], ["cd", "bc"]]))
@example(case=([["a", "b"]], [0.5], [["a", "b"], ["b", "a"], ["a", "c"], ["x", "y"]]))
@example(case=([["a", "a"]], [1.0], [["a", "a"], ["x", "x"]]))
@example(case=([["0", "00000"]], [MAX_VALUE], [["0", "00000"], ["00000", "0"]]))
@example(case=([["a", "b"]], [MIN_VALUE], [["a", "b"], ["b", "a"], ["a", "a"], ["b", "b"]]))
@example(case=([["a", "b"], ["b", "c"]], [MIN_VALUE, MIN_VALUE], [["a", "c"], ["c", "a"], ["a", "b"]]))
@example(case=([["a", "b"], ["c", "d"]], [2.0, 3.0], [["a", "d"], ["c", "b"], ["d", "d"], ["x", "a"], ["a", "x"]]))
@example(case=([["a", "b"], ["b", "c"], ["a", "c"], ["b", "a"], ["a", "b"]], [2.0, 3.0, 6.0, 0.5, 2.0], [["a", "c"], ["c", "a"], ["b", "c"], ["c", "b"]]))
@example(case=([["a", "aa"], ["aa", "a0"]], [2.0, 4.0], [["a", "a0"], ["a0", "a"], ["aaa", "a"]]))
@example(case=([[f"v{i}", f"v{i + 1}"] for i in range(MAX_EQUATIONS)], [MAX_VALUE] * MAX_EQUATIONS, [["v0", "v20"], ["v20", "v0"], ["v10", "v10"]]))
@example(case=([[f"v{i}", f"v{i + 1}"] for i in range(MAX_EQUATIONS)], [MIN_VALUE] * MAX_EQUATIONS, [["v0", "v20"], ["v20", "v0"], ["v10", "v10"]]))
@example(case=([["a", "b"]] * MAX_EQUATIONS, [2.0] * MAX_EQUATIONS, [["a", "b"], ["b", "a"]] * (MAX_QUERIES // 2)))
@example(case=([[f"a{i}", f"b{i}"] for i in range(MAX_EQUATIONS)], [1.0] * MAX_EQUATIONS, [[f"a{i}", f"b{(i + 1) % MAX_EQUATIONS}"] for i in range(MAX_QUERIES)]))
def test_division_answers_match_rational_paths(case: Case) -> None:
    equations, values, queries = case
    expected = reference(equations, values, queries)
    actual = Solution().calcEquation([pair.copy() for pair in equations], values.copy(), [pair.copy() for pair in queries])
    assert len(actual) == len(expected)
    for answer, ratio in zip(actual, expected, strict=True):
        if ratio == -1.0:
            assert answer == -1.0
        else:
            assert isclose(answer, ratio, rel_tol=1e-5, abs_tol=1e-5)
