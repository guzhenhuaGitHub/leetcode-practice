"""
2360. 图中的最长环
难度：困难

给你一个 n 个节点的 有向图 ，节点编号为 0 到 n - 1 ，其中每个节点 至多 有一条出边。

图用一个大小为 n 下标从 0 开始的数组 edges 表示，节点 i 到节点 edges[i] 之间有一条有向边。
如果节点 i 没有出边，那么 edges[i] == -1 。

请你返回图中的 最长 环，如果没有任何环，请返回 -1 。

一个环指的是起点和终点是 同一个 节点的路径。

示例 1：
https://assets.leetcode.com/uploads/2022/06/08/graph4drawio-5.png
输入：edges = [3,3,4,2,3]
输出去：3
解释：图中的最长环是：2 -> 4 -> 3 -> 2 。
这个环的长度为 3 ，所以返回 3 。

示例 2：
https://assets.leetcode.com/uploads/2022/06/07/graph4drawio-1.png
输入：edges = [2,-1,3,1]
输出：-1
解释：图中没有任何环。

提示：
n == edges.length
2 <= n <= 10^5
-1 <= edges[i] < n
edges[i] != i

解题提示：
1. 每个节点最多属于多少个环？
2. 每个节点至多属于一个环。从每个节点出发，找出其所在的环（如果存在）。记录已访问的节点，避免重复遍历同一个环。

https://leetcode.cn/problems/longest-cycle-in-a-graph/
"""

class Solution:
    def longestCycle(self, edges: list[int]) -> int:
        res = -1
        dist = [-1] * len(edges)
        visit = [-1] * len(edges)
        for i in range(len(edges)):
            u = i
            if visit[i] != -1:
                continue
            visit[i] = i
            if dist[i] == -1:
                dist[i] = 0
            while (v := edges[u]) != -1:
                if dist[v] != -1:
                    if visit[v] == visit[i]:
                        res = max(res, dist[u] + 1 - dist[v])
                    break
                else:
                    dist[v] = dist[u] + 1
                    visit[v] = visit[i]
                u = v

        return res


if __name__ == "__main__":
    cases = [
        [3, 3, 4, 2, 3],  # 3
        [2, -1, 3, 1],  # -1
    ]
    for edges in cases:
        print(Solution().longestCycle(edges))
