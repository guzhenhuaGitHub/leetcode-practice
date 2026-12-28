"""
399. 除法求值
难度：中等

给你一个变量对数组 equations 和一个实数值数组 values 作为已知条件，其中 equations[i] = [A_i, B_i] 和 values[i] 共同表示等式 A_i / B_i = values[i]。每个 A_i 或 B_i 是一个表示单个变量的字符串。

另有一些以数组 queries 表示的问题，其中 queries[j] = [C_j, D_j] 表示第 j 个问题，请你根据已知条件找出 C_j / D_j = ? 的结果作为答案。

返回所有问题的答案。如果存在某个无法确定的答案，则用 -1.0 替代这个答案。如果问题中出现了给定的已知条件中没有出现的字符串，也需要用 -1.0 替代这个答案。

注意：输入总是有效的。你可以假设除法运算中不会出现除数为 0 的情况，且不存在任何矛盾的结果。

注意：未在等式列表中出现的变量是未定义的，因此无法确定它们的答案。

示例 1：
输入：equations = [["a","b"],["b","c"]], values = [2.0,3.0], queries = [["a","c"],["b","a"],["a","e"],["a","a"],["x","x"]]
输出：[6.00000,0.50000,-1.00000,1.00000,-1.00000]
解释：
条件：a / b = 2.0, b / c = 3.0
问题：a / c = ?, b / a = ?, a / e = ?, a / a = ?, x / x = ?
结果：[6.0, 0.5, -1.0, 1.0, -1.0]
注意：x 是未定义的 => -1.0

示例 2：
输入：equations = [["a","b"],["b","c"],["bc","cd"]], values = [1.5,2.5,5.0], queries = [["a","c"],["c","b"],["bc","cd"],["cd","bc"]]
输出：[3.75000,0.40000,5.00000,0.20000]

示例 3：
输入：equations = [["a","b"]], values = [0.5], queries = [["a","b"],["b","a"],["a","c"],["x","y"]]
输出：[0.50000,2.00000,-1.00000,-1.00000]

提示：
1 <= equations.length <= 20
equations[i].length == 2
1 <= A_i.length, B_i.length <= 5
values.length == equations.length
0.0 < values[i] <= 20.0
1 <= queries.length <= 20
queries[i].length == 2
1 <= C_j.length, D_j.length <= 5
A_i, B_i, C_j, D_j 由小写英文字母与数字组成

解题提示：
1. 你能看出这是一个图论问题吗？

https://leetcode.cn/problems/evaluate-division/
"""

from dataclasses import dataclass, field


@dataclass(slots=True)
class UnionFind:
    _an: dict[str, str] = field(default_factory=dict)
    _w: dict[str, float] = field(default_factory=dict)

    def union(self, u: str, v: str, weight: float):
        an_u, wu = self.find(u)
        an_v, wv = self.find(v)
        if an_u == an_v:
            return
        self._an[an_u] = an_v
        self._w[an_u] = weight * wv / wu

    def find(self, v: str) -> tuple[str, float]:
        if (p := self._an.get(v)) is None:
            return (v, 1)
        an, wp = self.find(p)
        self._an[v] = an
        self._w[v] *= wp
        return (an, self._w[v])


class Solution:
    def calcEquation(
        self, equations: list[list[str]], values: list[float], queries: list[list[str]]
    ) -> list[float]:
        uf = UnionFind()
        vertexes: set[str] = set()
        for equation, val in zip(equations, values, strict=True):
            u, v = equation
            uf.union(u, v, val)
            vertexes.update((u, v))

        res = []
        for u, v in queries:
            if not (u in vertexes and v in vertexes):
                res.append(-1.0)
                continue
            an_u, w_u = uf.find(u)
            an_v, w_v = uf.find(v)
            res.append(w_u / w_v if an_u == an_v else -1.0)

        return res


if __name__ == "__main__":
    cases = [
        (
            [["a", "b"], ["b", "c"]],
            [2.0, 3.0],
            [["a", "c"], ["b", "a"], ["a", "e"], ["a", "a"], ["x", "x"]],
        ),  # [6.0, 0.5, -1.0, 1.0, -1.0]
        (
            [["a", "b"], ["b", "c"], ["bc", "cd"]],
            [1.5, 2.5, 5.0],
            [["a", "c"], ["c", "b"], ["bc", "cd"], ["cd", "bc"]],
        ),  # [3.75, 0.4, 5.0, 0.2]
        (
            [["a", "b"]],
            [0.5],
            [["a", "b"], ["b", "a"], ["a", "c"], ["x", "y"]],
        ),  # [0.5, 2.0, -1.0, -1.0]
    ]
    for equations, values, queries in cases:
        print(Solution().calcEquation(equations, values, queries))
