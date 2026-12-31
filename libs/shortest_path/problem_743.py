"""
743. 网络延迟时间
难度：中等

有 n 个网络节点，标记为 1 到 n。

给你一个列表 times，表示信号经过 有向 边的传递时间。 times[i] = (u_i, v_i, w_i)，其中 u_i 是源节点，v_i 是目标节点， w_i 是一个信号从源节点传递到目标节点的时间。

现在，从某个节点 K 发出一个信号。需要多久才能使所有节点都收到信号？如果不能使所有节点收到信号，返回 -1 。



示例 1：




输入：times = [[2,1,1],[2,3,1],[3,4,1]], n = 4, k = 2
输出：2


示例 2：


输入：times = [[1,2,1]], n = 2, k = 1
输出：1


示例 3：


输入：times = [[1,2,1]], n = 2, k = 2
输出：-1




提示：


        1 <= k <= n <= 100
        1 <= times.length <= 6000
        times[i].length == 3
        1 <= u_i, v_i <= n
        u_i != v_i
        0 <= w_i <= 100
        所有 (u_i, v_i) 对都 互不相同（即，不含重复边）

解题提示：
1. 我们在某个时刻访问每个节点。如果该时刻优于此前到达该节点的最快时间，则按排序顺序遍历其出边。或者，也可以使用 Dijkstra 算法。

https://leetcode.cn/problems/network-delay-time/
"""

from heapq import heappop, heappush


class Solution:
    def networkDelayTime(self, times: list[list[int]], n: int, k: int) -> int:
        visited, dist = [False] * (n + 1), [-1] * (n + 1)
        neighbors: list[list[tuple[int, int]]] = [[] for _ in range(n + 1)]
        for u, v, w in times:
            neighbors[u].append((w, v))

        dist[k] = 0

        heap = [(0, k)]
        while heap:
            w, u = heappop(heap)
            if visited[u]:
                continue
            dist[u] = w
            visited[u] = True
            for dw, v in neighbors[u]:
                if not visited[v]:
                    heappush(heap, (w + dw, v))

        return max(dist) if all(visited[i] for i in range(1, len(visited))) else -1


if __name__ == "__main__":
    cases = [
        ([[2, 1, 1], [2, 3, 1], [3, 4, 1]], 4, 2),  # 2
        ([[1, 2, 1]], 2, 1),  # 1
        ([[1, 2, 1]], 2, 2),  # -1
        ([[1, 2, 100], [2, 1, 100]], 2, 2),  # 100
        (
            [
                [2, 4, 10],
                [5, 2, 38],
                [3, 4, 33],
                [4, 2, 76],
                [3, 2, 64],
                [1, 5, 54],
                [1, 4, 98],
                [2, 3, 61],
                [2, 1, 0],
                [3, 5, 77],
                [5, 1, 34],
                [3, 1, 79],
                [5, 3, 2],
                [1, 2, 59],
                [4, 3, 46],
                [5, 4, 44],
                [2, 5, 89],
                [4, 5, 21],
                [1, 3, 86],
                [4, 1, 95],
            ],
            5,
            1,
        ),  # 69
    ]
    for times, n, k in cases:
        print(Solution().networkDelayTime(times, n, k))
