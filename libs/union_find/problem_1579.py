"""
1579. 保证图可完全遍历
难度：困难

Alice 和 Bob 共有一个无向图，其中包含 n 个节点和 3 种类型的边：

类型 1：只能由 Alice 遍历。
类型 2：只能由 Bob 遍历。
类型 3：Alice 和 Bob 都可以遍历。

给你一个数组 edges，其中 edges[i] = [type_i, u_i, v_i] 表示节点 u_i 和 v_i 之间存在类型为 type_i 的双向边。请你在保证图仍能够被 Alice 和 Bob 完全遍历的前提下，找出可以删除的最大边数。如果从任何节点开始，Alice 和 Bob 都可以到达所有其他节点，则认为图是可以完全遍历的。

返回可以删除的最大边数，如果 Alice 和 Bob 无法完全遍历图，则返回 -1。

示例 1：
输入：n = 4, edges = [[3,1,2],[3,2,3],[1,1,3],[1,2,4],[1,1,2],[2,3,4]]
输出：2
解释：如果删除 [1,1,2] 和 [1,1,3] 这两条边，Alice 和 Bob 仍然可以完全遍历这个图。再删除任何其他的边都无法保证图可以完全遍历。所以可以删除的最大边数是 2。

示例 2：
输入：n = 4, edges = [[3,1,2],[3,2,3],[1,1,4],[2,1,4]]
输出：0
解释：注意，删除任何一条边都会使 Alice 和 Bob 无法完全遍历这个图。

示例 3：
输入：n = 4, edges = [[3,2,3],[1,1,2],[2,3,4]]
输出：-1
解释：在当前图中，Alice 无法从其他节点到达节点 4。类似地，Bob 也不能达到节点 1。因此，图无法完全遍历。

提示：
1 <= n <= 10^5
1 <= edges.length <= min(10^5, 3 * n * (n-1) / 2)
edges[i].length == 3
1 <= edges[i][0] <= 3
1 <= edges[i][1] < edges[i][2] <= n
所有元组 (type_i, u_i, v_i) 互不相同

解题提示：
1. 尝试构建网络，而不是删除多余的边。
2. 假设你已经得到了删除多余边后的最终图。考虑仅由 Alice 可遍历的边构成的子图。这个子图具有什么样的结构？它包含多少条边？
3. 对 Alice 和 Bob 都使用并查集。
4. 优先使用类型 3 的边，再用其他边连接剩余的孤立节点。

https://leetcode.cn/problems/remove-max-number-of-edges-to-keep-graph-fully-traversable/
"""

from dataclasses import InitVar, dataclass, field


@dataclass(slots=True)
class UnionFind:
    _len: InitVar[int]
    _an: list[int] = field(init=False)
    _size: list[int] = field(init=False)

    def __post_init__(self, _len: int):
        self._an = list(range(_len + 1))
        self._size = [1] * (_len + 1)

    def union(self, u: int, v: int) -> bool:
        if (an_u := self.find(u)) == (an_v := self.find(v)):
            return False
        smaller, bigger = (an_u, an_v) if self._size[an_u] < self._size[an_v] else (an_v, an_u)
        self._an[smaller] = bigger
        self._size[bigger] += self._size[smaller]
        return True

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
    def maxNumEdgesToRemove(self, n: int, edges: list[list[int]]) -> int:
        res, union1, union2 = 0, 0, 0
        uf1, uf2 = UnionFind(n), UnionFind(n)
        for t, u, v in edges:
            if t != 3:
                continue
            if not uf1.union(u, v) or not uf2.union(u, v):
                res += 1
            else:
                union1 += 1
                union2 += 1

        if union1 == union2 == n - 1:
            return len(edges) - (n - 1)

        for t, u, v in edges:
            if t == 1:
                if not uf1.union(u, v):
                    res += 1
                else:
                    union1 += 1
            elif t == 2:
                if not uf2.union(u, v):
                    res += 1
                else:
                    union2 += 1
        return res if union1 == union2 == n - 1 else -1


if __name__ == "__main__":
    cases = [
        (4, [[3, 1, 2], [3, 2, 3], [1, 1, 3], [1, 2, 4], [1, 1, 2], [2, 3, 4]]),  # 2
        (4, [[3, 1, 2], [3, 2, 3], [1, 1, 4], [2, 1, 4]]),  # 0
        (4, [[3, 2, 3], [1, 1, 2], [2, 3, 4]]),  # -1
    ]
    for n, edges in cases:
        print(Solution().maxNumEdgesToRemove(n, edges))
