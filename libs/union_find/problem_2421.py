"""
2421. 好路径的数目
难度：困难

给你一棵 n 个节点的树（连通无向无环的图），节点编号从 0 到 n - 1 且恰好有 n - 1 条边。

给你一个长度为 n 下标从 0 开始的整数数组 vals ，分别表示每个节点的值。同时给你一个二维整数数组 edges ，其中 edges[i] = [a_i, b_i] 表示节点 a_i 和 b_i 之间有一条 无向 边。

一条 好路径 需要满足以下条件：
1. 开始节点和结束节点的值 相同 。
2. 开始节点和结束节点中间的所有节点值都 小于等于 开始节点的值（也就是说开始节点的值应该是路径上所有节点的最大值）。

请你返回不同好路径的数目。

注意，一条路径和它反向的路径算作 同一 路径。比方说，0 -> 1 与 1 -> 0 视为同一条路径。单个节点也视为一条合法路径。

示例 1：
https://assets.leetcode.com/uploads/2022/08/04/f9caaac15b383af9115c5586779dec5.png

输入：vals = [1,3,2,1,3], edges = [[0,1],[0,2],[2,3],[2,4]]
输出：6
解释：总共有 5 条单个节点的好路径。
还有 1 条好路径：1 -> 0 -> 2 -> 4 。
（反方向的路径 4 -> 2 -> 0 -> 1 视为跟 1 -> 0 -> 2 -> 4 一样的路径）
注意 0 -> 2 -> 3 不是一条好路径，因为 vals[2] > vals[0] 。

示例 2：
https://assets.leetcode.com/uploads/2022/08/04/149d3065ec165a71a1b9aec890776ff.png

输入：vals = [1,1,2,2,3], edges = [[0,1],[1,2],[2,3],[2,4]]
输出：7
解释：总共有 5 条单个节点的好路径。
还有 2 条好路径：0 -> 1 和 2 -> 3 。

示例 3：
https://assets.leetcode.com/uploads/2022/08/04/31705e22af3d9c0a557459bc7d1b62d.png

输入：vals = [1], edges = []
输出：1
解释：这棵树只有一个节点，所以只有一条好路径。

提示：
n == vals.length
1 <= n <= 3 * 10^4
0 <= vals[i] <= 10^5
edges.length == n - 1
edges[i].length == 2
0 <= a_i, b_i < n
a_i != b_i
edges 表示一棵合法的树。

解题提示：
1. 你能按值从小到大处理节点吗？
2. 尝试按节点值从小到大的顺序构建图。
3. 并查集能否提供帮助？

https://leetcode.cn/problems/number-of-good-paths/
"""

from collections import Counter
from dataclasses import InitVar, dataclass, field


@dataclass(slots=True)
class UnionFind:
    len: InitVar[int]
    _an: list[int] = field(init=False)
    _size: list[int] = field(init=False)

    def __post_init__(self, len: int):
        self._an = list(range(len))
        self._size = [1] * len

    def union(self, u: int, v: int):
        if (an_u := self.find(u)) == (an_v := self.find(v)):
            return
        smaller, bigger = (an_u, an_v) if self._size[an_u] < self._size[an_v] else (an_v, an_u)
        self._an[smaller] = bigger
        self._size[bigger] += self._size[smaller]

    def find(self, v: int):
        an = v
        while (prnt := self._an[an]) != an:
            an = prnt
        p = v
        while (prnt := self._an[p]) != p:
            self._an[p] = an
            p = prnt
        return an


class Solution:
    def numberOfGoodPaths(self, vals: list[int], edges: list[list[int]]) -> int:
        graph: dict[int, list[int]] = {}
        N = len(vals)
        for u, v in edges:
            if u not in graph:
                graph[u] = []
            if v not in graph:
                graph[v] = []
            graph[u].append(v)
            graph[v].append(u)

        visited = set()
        ids: list[list[int]] = []
        for i, val in sorted(enumerate(vals), key=lambda item: item[1]):
            if not ids or vals[ids[-1][0]] != val:
                ids.append([])
            ids[-1].append(i)

        uf = UnionFind(N)
        res = cc = N
        for vs in ids:
            for v in vs:
                for u in graph.get(v) or []:
                    if u not in visited:
                        continue
                    uf.union(u, v)
                    cc -= 1
                visited.add(v)
            if len(vs) > 1:
                if cc == 1:
                    res += self._combination_count(len(vs))
                else:
                    res += sum(
                        self._combination_count(count)
                        for count in Counter(uf.find(v) for v in vs).values()
                    )
        return res

    def _combination_count(self, n: int) -> int:
        return n * (n - 1) // 2


if __name__ == "__main__":
    MAX_NODES = 3 * 10**4

    cases = [
        ([1, 3, 2, 1, 3], [[0, 1], [0, 2], [2, 3], [2, 4]]),  # 6
        ([1, 1, 2, 2, 3], [[0, 1], [1, 2], [2, 3], [2, 4]]),  # 7
        ([1], []),  # 1
        ([0] * MAX_NODES, [[i, i + 1] for i in range(MAX_NODES - 1)]),  # 450015000
        ([2, 2, 2], [[0, 1], [1, 2]]),  # 6
    ]
    for vals, edges in cases:
        print(Solution().numberOfGoodPaths(vals, edges))
