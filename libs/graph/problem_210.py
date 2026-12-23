"""
210. 课程表 II
难度：中等

现在你总共有 numCourses 门课需要选，记为 0 到 numCourses - 1。
给你一个数组 prerequisites ，其中 prerequisites[i] = [ai, bi] ，
表示在选修课程 ai 前 必须 先选修 bi 。

例如，想要学习课程 0 ，你需要先完成课程 1 ，我们用一个匹配来表示：[0,1] 。

返回你为了学完所有课程所安排的学习顺序。可能会有多个正确的顺序，你只要返回 任意一种 就可以了。
如果不可能完成所有课程，返回 一个空数组 。

示例 1：
输入：numCourses = 2, prerequisites = [[1,0]]
输出：[0,1]
解释：总共有 2 门课程。要学习课程 1，你需要先完成课程 0。因此，正确的课程顺序为 [0,1] 。

示例 2：
输入：numCourses = 4, prerequisites = [[1,0],[2,0],[3,1],[3,2]]
输出：[0,2,1,3]
解释：总共有 4 门课程。要学习课程 3，你应该先完成课程 1 和课程 2。
并且课程 1 和课程 2 都应该排在课程 0 之后。
因此，一个正确的课程顺序是 [0,1,2,3] 。另一个正确的排序是 [0,2,1,3] 。

示例 3：
输入：numCourses = 1, prerequisites = []
输出：[0]

提示：
1 <= numCourses <= 2000
0 <= prerequisites.length <= numCourses * (numCourses - 1)
prerequisites[i].length == 2
0 <= ai, bi < numCourses
ai != bi
所有 [ai, bi] 互不相同

解题提示：
1. 本题等价于求有向图的拓扑排序。若图中存在环，则无法得到拓扑序，也就无法修完所有课程。
2. 通过 DFS 实现拓扑排序 - 一个讲解拓扑排序基本概念的优秀教程。
3. 拓扑排序也可以通过 BFS 实现。

https://leetcode.cn/problems/course-schedule-ii/
"""

from collections import deque


class Solution:
    def findOrder(self, numCourses: int, prerequisites: list[list[int]]) -> list[int]:
        graph: dict[int, list[int]] = {}
        remaining: list[int] = [0] * numCourses
        for v, u in prerequisites:
            if u not in graph:
                graph[u] = []
            graph[u].append(v)
            remaining[v] += 1

        queue = deque(i for i, n in enumerate(remaining) if n == 0)
        res = []

        while queue:
            u = queue.popleft()
            res.append(u)

            if u not in graph:
                continue
            for v in graph[u]:
                remaining[v] -= 1
                if remaining[v] == 0:
                    queue.append(v)

        return res if len(res) == numCourses else []


if __name__ == "__main__":
    cases = [
        # (2, [[1, 0]]),  # [0,1]
        # (4, [[1, 0], [2, 0], [3, 1], [3, 2]]),  # [0,2,1,3]
        # (1, []),  # [0]
        (4, [[1, 0], [2, 1], [0, 2]]),  # []
    ]
    for num_courses, prerequisites in cases:
        print(Solution().findOrder(num_courses, prerequisites))
