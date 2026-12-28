"""
685. 冗余连接 II
难度：困难

在本问题中，有根树指满足以下条件的有向图。该树只有一个根节点，所有其他节点都是该根节点的后继。该树除了根节点之外的每一个节点都有且只有一个父节点，而根节点没有父节点。

输入一个有向图，该图由一个有着 n 个节点（节点值不重复，从 1 到 n）的树及一条附加的有向边构成。附加的边包含在 1 到 n 中的两个不同顶点间，这条附加的边不属于树中已存在的边。

结果图是一个以边组成的二维数组 edges。每个元素是一对 [u_i, v_i]，用以表示有向图中连接顶点 u_i 和顶点 v_i 的边，其中 u_i 是 v_i 的一个父节点。

返回一条能删除的边，使得剩下的图是有 n 个节点的有根树。若有多个答案，返回最后出现在给定二维数组的答案。

示例 1：
输入：edges = [[1,2],[1,3],[2,3]]
输出：[2,3]

示例 2：
输入：edges = [[1,2],[2,3],[3,4],[4,1],[1,5]]
输出：[4,1]

提示：
n == edges.length
3 <= n <= 1000
edges[i].length == 2
1 <= u_i, v_i <= n

https://leetcode.cn/problems/redundant-connection-ii/
"""

from dataclasses import InitVar, dataclass, field


@dataclass(slots=True)
class UnionFind:
    _len: InitVar[int]
    _an: list[int] = field(init=False)

    def __post_init__(self, _len: int):
        self._an = list(range(_len + 1))

    def union(self, u: int, v: int) -> bool:
        if (an_u := self.find(u)) == (an_v := self.find(v)):
            return False
        self._an[an_v] = an_u
        return True

    def find(self, a: int) -> int:
        an = a
        while (next := self._an[an]) != an:
            an = next
        p = a
        while (next := self._an[p]) != p:
            self._an[p] = an
            p = next
        return an


class Solution:
    def findRedundantDirectedConnection(self, edges: list[list[int]]) -> list[int]:
        us: list[int] = [0] * (len(edges) + 1)
        prev_edge: list[int] | None = None
        next_edge: list[int] | None = None

        for u, v in edges:
            if not us[v]:
                us[v] = u
            else:
                prev_edge = [us[v], v]
                next_edge = [u, v]

        uf = UnionFind(len(edges))
        if prev_edge and next_edge:
            for u, v in edges:
                if u != next_edge[0] or v != next_edge[1]:
                    if not uf.union(u, v):
                        return prev_edge
            return next_edge
        else:
            for u, v in edges:
                if not uf.union(u, v):
                    return [u, v]
            return []


if __name__ == "__main__":
    cases = [
        [[1, 2], [1, 3], [2, 3]],  # [2, 3]
        [[1, 2], [2, 3], [3, 4], [4, 1], [1, 5]],  # [4, 1]
        [[3, 2], [1, 2], [2, 3]],  # [3, 2]
    ]
    for edges in cases:
        print(Solution().findRedundantDirectedConnection(edges))
