"""
542. 01 矩阵
难度：中等

给定一个由 0 和 1 组成的矩阵 mat，请输出一个大小相同的矩阵，其中每一个格子是 mat 中对应位置元素到最近的 0 的距离。

两个相邻元素间的距离为 1 。

示例 1：
图示：https://pic.leetcode.cn/1626667201-NCWmuP-image.png
输入：mat = [[0,0,0],[0,1,0],[0,0,0]]
输出：[[0,0,0],[0,1,0],[0,0,0]]

示例 2：
图示：https://pic.leetcode.cn/1626667205-xFxIeK-image.png
输入：mat = [[0,0,0],[0,1,0],[1,1,1]]
输出：[[0,0,0],[0,1,0],[1,2,1]]

提示：
m == mat.length
n == mat[i].length
1 <= m, n <= 10^4
1 <= m * n <= 10^4
官方第 5 条约束缺少中文原文，仅提供英文，未自行翻译。
mat 中至少有一个 0

https://leetcode.cn/problems/01-matrix/
"""


class Solution:
    def updateMatrix(self, mat: list[list[int]]) -> list[list[int]]:
        rows, cols = len(mat), len(mat[0])
        res = [[0] * cols for _ in range(rows)]
        dist = 0
        bfs: list[tuple[int, int]] = []
        for i in range(rows):
            for j in range(cols):
                if mat[i][j]:
                    continue
                bfs.append((i, j))

        if len(bfs) == rows * cols:
            return res

        while bfs:
            news = []
            dist += 1
            for i, j in bfs:
                for di, dj in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    if (
                        not (0 <= (ni := i + di) < rows and 0 <= (nj := j + dj) < cols)
                        or not mat[ni][nj]
                        or res[ni][nj]
                    ):
                        continue

                    res[ni][nj] = dist
                    news.append((ni, nj))

            bfs = news

        return res


if __name__ == "__main__":
    cases = [
        [[0, 0, 0], [0, 1, 0], [0, 0, 0]],  # [[0,0,0],[0,1,0],[0,0,0]]
        [[0, 0, 0], [0, 1, 0], [1, 1, 1]],  # [[0,0,0],[0,1,0],[1,2,1]]
    ]
    for mat in cases:
        print(Solution().updateMatrix(mat))
