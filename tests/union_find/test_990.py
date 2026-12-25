from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.union_find.problem_990 import Solution

LETTERS = "abcdefghijklmnopqrstuvwxyz"
MAX_EQUATIONS = 500


def reference(equations: list[str]) -> bool:
    reachable = [1 << node for node in range(len(LETTERS))]
    for equation in equations:
        if equation[1] == "=":
            u, v = ord(equation[0]) - ord("a"), ord(equation[3]) - ord("a")
            reachable[u] |= 1 << v
            reachable[v] |= 1 << u
    # 等式图的传递闭包；同一连通分量内不能出现不等式。
    for middle in range(len(LETTERS)):
        for node in range(len(LETTERS)):
            if reachable[node] & (1 << middle):
                reachable[node] |= reachable[middle]
    return all(
        not (reachable[ord(equation[0]) - ord("a")] & (1 << (ord(equation[3]) - ord("a"))))
        for equation in equations if equation[1] == "!"
    )


@st.composite
def cases(draw: st.DrawFn) -> list[str]:
    letter = st.sampled_from(LETTERS)
    if draw(st.booleans()):
        equation = st.builds(lambda u, operator, v: u + operator + v,
                             letter, st.sampled_from(["==", "!="]), letter)
        return draw(st.lists(equation, min_size=1, max_size=MAX_EQUATIONS))
    # 随机整数赋值保证一部分样例可满足，不过滤生成结果。
    values = draw(st.lists(st.integers(0, 25), min_size=26, max_size=26))
    pairs = draw(st.lists(st.tuples(letter, letter), min_size=1, max_size=MAX_EQUATIONS))
    return [u + ("==" if values[ord(u) - ord("a")] == values[ord(v) - ord("a")]
                 else "!=") + v for u, v in pairs]


@settings(max_examples=100, derandomize=True)
@given(equations=cases())
@example(equations=["a==b", "b!=a"])
@example(equations=["b==a", "a==b"])
@example(equations=["a==b", "b==c", "a==c"])
@example(equations=["a==b", "b!=c", "c==a"])
@example(equations=["c==c", "b==d", "x!=z"])
@example(equations=["a==a"])
@example(equations=["z!=z"])
@example(equations=["a!=z"])
@example(equations=["a==z"])
@example(equations=["a!=c", "a==b", "b==c"])
@example(equations=["a!=b", "b!=c", "a!=c"])
@example(equations=[LETTERS[i] + "==" + LETTERS[i + 1] for i in range(25)] + ["a!=z"])
@example(equations=["a==a"] * MAX_EQUATIONS)
@example(equations=["a!=a"] * MAX_EQUATIONS)
@example(equations=["a!=z"] * MAX_EQUATIONS)
@example(equations=["a==z"] * (MAX_EQUATIONS - 1) + ["z!=a"])
def test_equations_match_equality_reachability(equations: list[str]) -> None:
    assert Solution().equationsPossible(equations.copy()) is reference(equations)
