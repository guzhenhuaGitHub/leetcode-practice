"""
1129. 颜色交替的最短路径
难度：中等

给定一个整数 n，即有向图中的节点数，其中节点标记为 0 到 n - 1。图中的每条边为红色或者蓝色，并且可能存在自环或平行边。

给定两个数组 redEdges 和 blueEdges，其中：

redEdges[i] = [a_i, b_i] 表示图中存在一条从节点 a_i 到节点 b_i 的红色有向边，
blueEdges[j] = [u_j, v_j] 表示图中存在一条从节点 u_j 到节点 v_j 的蓝色有向边。

返回长度为 n 的数组 answer，其中 answer[X] 是从节点 0 到节点 X 的红色边和蓝色边交替出现的最短路径的长度。
如果不存在这样的路径，那么 answer[x] = -1。

示例 1：
输入：n = 3, red_edges = [[0,1],[1,2]], blue_edges = []
输出：[0,1,-1]

示例 2：
输入：n = 3, red_edges = [[0,1]], blue_edges = [[2,1]]
输出：[0,1,-1]

提示：
1 <= n <= 100
0 <= redEdges.length, blueEdges.length <= 400
redEdges[i].length == blueEdges[j].length == 2
0 <= a_i, b_i, u_j, v_j < n

解题提示：
1. 进行广度优先搜索，其中“节点”实际上是 (Node, 最后一条边的颜色)。

https://leetcode.cn/problems/shortest-path-with-alternating-colors/
"""

from collections import deque


class Solution:
    def shortestAlternatingPaths(
        self, n: int, redEdges: list[list[int]], blueEdges: list[list[int]]
    ) -> list[int]:
        dist: list[list[int]] = [[-1] * 2 for _ in range(n)]
        dist[0][0] = dist[0][1] = 0
        reds, blues = self._make_edges(redEdges), self._make_edges(blueEdges)
        queue: deque[tuple[int, int]] = deque(((0, 0), (0, 1)))

        while queue:
            u, prev_edge = queue.popleft()
            next_edge, next_dist = prev_edge ^ 1, dist[u][prev_edge] + 1

            if u not in (edges := blues if prev_edge else reds):
                continue
            for v in edges[u]:
                if dist[v][next_edge] != -1:
                    continue
                dist[v][next_edge] = next_dist
                queue.append((v, next_edge))

        return [min(s) if all(x >= 0 for x in s) else sum(s) + 1 for s in dist]

    def _make_edges(self, edges: list[list[int]]) -> dict[int, list[int]]:
        res: dict[int, list[int]] = {}
        for u, v in edges:
            if u not in res:
                res[u] = []
            res[u].append(v)
        return res


if __name__ == "__main__":
    cases = [
        (3, [[0, 1], [1, 2]], []),  # [0,1,-1]
        (3, [[0, 1]], [[2, 1]]),  # [0,1,-1]
        (3, [[0, 1], [1, 2]], [[1, 1]]),  # [0, 1, 3]
    ]
    for n, red_edges, blue_edges in cases:
        print(Solution().shortestAlternatingPaths(n, red_edges, blue_edges))
