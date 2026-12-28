"""
1697. 检查边长度限制的路径是否存在
难度：困难

给你一个 n 个点组成的无向图边集 edgeList，其中 edgeList[i] = [u_i, v_i, dis_i] 表示点 u_i 和点 v_i 之间有一条长度为 dis_i 的边。请注意，两个点之间可能有 超过一条边。

给你一个查询数组 queries，其中 queries[j] = [p_j, q_j, limit_j]，你的任务是对于每个查询 queries[j]，判断是否存在从 p_j 到 q_j 的路径，且这条路径上的每一条边都 严格小于 limit_j。

请你返回一个 布尔数组 answer，其中 answer.length == queries.length，当 queries[j] 的查询结果为 true 时，answer 第 j 个值为 true，否则为 false。

示例 1：
https://assets.leetcode.cn/aliyun-lc-upload/uploads/2020/12/19/h.png

输入：n = 3, edgeList = [[0,1,2],[1,2,4],[2,0,8],[1,0,16]], queries = [[0,1,2],[0,2,5]]
输出：[false,true]
解释：上图为给定的输入数据。注意到 0 和 1 之间有两条重边，分别为 2 和 16。
对于第一个查询，0 和 1 之间没有小于 2 的边，所以我们返回 false。
对于第二个查询，有一条路径（0 -> 1 -> 2）两条边都小于 5，所以这个查询我们返回 true。

示例 2：
https://assets.leetcode.cn/aliyun-lc-upload/uploads/2020/12/19/q.png

输入：n = 5, edgeList = [[0,1,10],[1,2,5],[2,3,9],[3,4,13]], queries = [[0,4,14],[1,4,13]]
输出：[true,false]
解释：上图为给定数据。

提示：
2 <= n <= 10^5
1 <= edgeList.length, queries.length <= 10^5
edgeList[i].length == 3
queries[j].length == 3
0 <= u_i, v_i, p_j, q_j <= n - 1
u_i != v_i
p_j != q_j
1 <= dis_i, limit_j <= 10^9
两个点之间可能有 多条 边。

解题提示：
1. 所有查询都是预先给出的。能否通过重新排列查询顺序来避免重复计算？

https://leetcode.cn/problems/checking-existence-of-edge-length-limited-paths/
"""

from dataclasses import InitVar, dataclass, field


@dataclass(slots=True)
class UnionFind:
    _len: InitVar[int]
    _an: list[int] = field(init=False)
    _size: list[int] = field(init=False)

    def __post_init__(self, _len: int):
        self._an = list(range(_len))
        self._size = [1] * _len

    def union(self, u: int, v: int):
        if (an_u := self.find(u)) == (an_v := self.find(v)):
            return
        smaller, bigger = (an_u, an_v) if self._size[an_u] < self._size[an_v] else (an_v, an_u)
        self._an[smaller] = bigger
        self._size[bigger] += self._size[smaller]

    def find(self, v: int):
        an = v
        while (parent := self._an[an]) != an:
            an = parent
        p = v
        while (parent := self._an[p]) != p:
            self._an[p] = an
            p = parent
        return an


class Solution:
    def distanceLimitedPathsExist(
        self, n: int, edgeList: list[list[int]], queries: list[list[int]]
    ) -> list[bool]:
        edge_list = sorted(edgeList, key=lambda edge: edge[2])
        query_indices = sorted(range(len(queries)), key=lambda i: queries[i][2])
        visited_index = 0
        uf = UnionFind(n)
        res = [False] * len(queries)
        for i in query_indices:
            u, v, limit = queries[i]
            while visited_index < len(edge_list) and (edge := edge_list[visited_index])[2] < limit:
                uf.union(edge[0], edge[1])
                visited_index += 1
            res[i] = uf.find(u) == uf.find(v)
        return res


if __name__ == "__main__":
    cases = [
        (
            3,
            [[0, 1, 2], [1, 2, 4], [2, 0, 8], [1, 0, 16]],
            [[0, 1, 2], [0, 2, 5]],
        ),  # [False, True]
        (
            5,
            [[0, 1, 10], [1, 2, 5], [2, 3, 9], [3, 4, 13]],
            [[0, 4, 14], [1, 4, 13]],
        ),  # [True, False]
    ]
    for n, edge_list, queries in cases:
        print(Solution().distanceLimitedPathsExist(n, edge_list, queries))
