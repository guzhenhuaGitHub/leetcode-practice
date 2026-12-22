"""
994. 腐烂的橘子
难度：中等

在给定的 m x n 网格 grid 中，每个单元格可以有以下三个值之一：

值 0 代表空单元格；
值 1 代表新鲜橘子；
值 2 代表腐烂的橘子。

每分钟，腐烂的橘子周围 4 个方向上相邻的新鲜橘子都会腐烂。

返回直到单元格中没有新鲜橘子为止所必须经过的最小分钟数。如果不可能，返回 -1。

示例 1：
图示：https://assets.leetcode.cn/aliyun-lc-upload/uploads/2019/02/16/oranges.png
输入：grid = [[2,1,1],[1,1,0],[0,1,1]]
输出：4

示例 2：
输入：grid = [[2,1,1],[0,1,1],[1,0,1]]
输出：-1
解释：左下角的橘子（第 2 行， 第 0 列）永远不会腐烂，因为腐烂只会发生在 4 个方向上。

示例 3：
输入：grid = [[0,2]]
输出：0
解释：因为 0 分钟时已经没有新鲜橘子了，所以答案就是 0 。

提示：
m == grid.length
n == grid[i].length
1 <= m, n <= 10
grid[i][j] 仅为 0、1 或 2

https://leetcode.cn/problems/rotting-oranges/
"""


class Solution:
    def orangesRotting(self, grid: list[list[int]]) -> int:
        rows, cols = len(grid), len(grid[0])
        rottings: list[tuple[int, int]] = []
        good_count = 0
        minutes = 0

        for i in range(rows):
            for j in range(cols):
                if grid[i][j] == 1:
                    good_count += 1
                elif grid[i][j] == 2:
                    rottings.append((i, j))

        while rottings:
            new_rotting = []
            for i, j in rottings:
                for di, dj in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    if (
                        not (0 <= (ni := i + di) < rows and 0 <= (nj := j + dj) < cols)
                        or grid[ni][nj] != 1
                    ):
                        continue
                    grid[ni][nj] = 2
                    good_count -= 1
                    new_rotting.append((ni, nj))
                    if good_count == 0:
                        return minutes + 1
            rottings = new_rotting
            if new_rotting:
                minutes += 1

        return -1 if good_count > 0 else minutes


if __name__ == "__main__":
    cases = [
        [[2, 1, 1], [1, 1, 0], [0, 1, 1]],  # 4
        [[2, 1, 1], [0, 1, 1], [1, 0, 1]],  # -1
        [[0, 2]],  # 0
    ]
    for grid in cases:
        print(Solution().orangesRotting(grid))
