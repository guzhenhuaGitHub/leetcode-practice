"""
200. 岛屿数量
难度：中等

给你一个由 '1'（陆地）和 '0'（水）组成的的二维网格，请你计算网格中岛屿的数量。

岛屿总是被水包围，并且每座岛屿只能由水平方向和/或竖直方向上相邻的陆地连接形成。

此外，你可以假设该网格的四条边均被水包围。

示例 1：
输入：grid = [
  ['1','1','1','1','0'],
  ['1','1','0','1','0'],
  ['1','1','0','0','0'],
  ['0','0','0','0','0']
]
输出：1

示例 2：
输入：grid = [
  ['1','1','0','0','0'],
  ['1','1','0','0','0'],
  ['0','0','1','0','0'],
  ['0','0','0','1','1']
]
输出：3

提示：
m == grid.length
n == grid[i].length
1 <= m, n <= 300
grid[i][j] 的值为 '0' 或 '1'

https://leetcode.cn/problems/number-of-islands/
"""


class Solution:
    def numIslands(self, grid: list[list[str]]) -> int:
        rows, cols = len(grid), len(grid[0])
        flags = [[0] * cols for _ in range(rows)]
        num = 0
        for i in range(rows):
            for j in range(cols):
                if not (not flags[i][j] and grid[i][j] == "1"):
                    continue
                num += 1
                flags[i][j] = 1
                stack = [(i, j)]
                while stack:
                    x, y = stack.pop()
                    for dx, dy in ((-1, 0), (0, -1), (1, 0), (0, 1)):
                        if (
                            (0 <= (nx := x + dx) < rows and 0 <= (ny := y + dy) < cols)
                            and not flags[nx][ny]
                            and grid[nx][ny] == "1"
                        ):
                            flags[nx][ny] = 1
                            stack.append((nx, ny))

        return num


if __name__ == "__main__":
    cases = [
        [list(row) for row in ("11110", "11010", "11000", "00000")],  # 1
        [list(row) for row in ("11000", "11000", "00100", "00011")],  # 3
    ]
    for grid in cases:
        print(Solution().numIslands(grid))
