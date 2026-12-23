"""
1192. 查找集群内的关键连接
难度：困难

力扣数据中心有 n 台服务器，分别按从 0 到 n-1 的方式进行了编号。
它们之间以 服务器到服务器 的形式相互连接组成了一个内部集群，连接是无向的。
用 connections 表示集群网络，connections[i] = [a, b] 表示服务器 a 和 b 之间形成连接。
任何服务器都可以直接或者间接地通过网络到达任何其他服务器。

关键连接 是在该集群中的重要连接，假如我们将它移除，便会导致某些服务器无法访问其他服务器。

请你以任意顺序返回该集群内的所有 关键连接 。

示例 1：
https://assets.leetcode.cn/aliyun-lc-upload/original_images/critical-connections-in-a-network.png
输入：n = 4, connections = [[0,1],[1,2],[2,0],[1,3]]
输出：[[1,3]]
解释：[[3,1]] 也是正确的。

示例 2:
输入：n = 2, connections = [[0,1]]
输出：[[0,1]]

提示：
2 <= n <= 10^5
n - 1 <= connections.length <= 10^5
0 <= ai, bi <= n - 1
ai != bi
不存在重复的连接

解题提示：
1. 使用 Tarjan 算法。

https://leetcode.cn/problems/critical-connections-in-a-network/
"""


class Solution:
    def criticalConnections(self, n: int, connections: list[list[int]]) -> list[list[int]]:
        graph: list[list[int]] = [[] for _ in range(n)]
        for u, v in connections:
            graph[u].append(v)
            graph[v].append(u)
        dfn, low, idx = [-1] * n, [-1] * n, 0
        stack: list[tuple[int, int, int]] = []
        res = []

        dfn[0] = low[0] = idx
        idx += 1
        stack.append((0, -1, 0))
        while stack:
            node, parent, next_index = stack[-1]
            if not (next_index < len(graph[node])):
                if parent >= 0:
                    if low[node] > dfn[parent]:
                        res.append([parent, node])
                    low[parent] = min(low[parent], low[node])
                stack.pop()
            else:
                next_node = graph[node][next_index]
                stack[-1] = node, parent, next_index + 1
                if next_node == parent:
                    continue
                elif dfn[next_node] == -1:
                    dfn[next_node] = low[next_node] = idx
                    idx += 1
                    stack.append((next_node, node, 0))
                else:
                    low[node] = min(dfn[next_node], low[node])

        return res


if __name__ == "__main__":
    cases = [
        (4, [[0, 1], [1, 2], [2, 0], [1, 3]]),  # [[1,3]]
        (2, [[0, 1]]),  # [[0,1]]
    ]
    for n, connections in cases:
        print(Solution().criticalConnections(n, connections))
