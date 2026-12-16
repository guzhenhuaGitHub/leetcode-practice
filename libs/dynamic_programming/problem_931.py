"""
931. 下降路径最小和
难度：中等

给你一个 n x n 的 方形 整数数组 matrix ，请你找出并返回通过 matrix 的下降路径的最小和。

下降路径 可以从第一行中的任何元素开始，并从每一行中选择一个元素。在下一行选择的元素和当前行所选元素最多相隔一列（即位于正下方或者沿对角线向左或者向右的第一个元素）。具体来说，位置 (row, col) 的下一个元素应当是 (row + 1, col - 1)、(row + 1, col) 或者 (row + 1, col + 1)。

示例 1：
图片：https://pic.leetcode.cn/1729566253-aneDag-image.png
输入：matrix = [[2,1,3],[6,5,4],[7,8,9]]
输出：13
解释：如图所示，为和最小的两条下降路径

示例 2：
图片：https://pic.leetcode.cn/1729566282-dtXwRd-image.png
输入：matrix = [[-19,57],[-40,-5]]
输出：-59
解释：如图所示，为和最小的下降路径

提示：
n == matrix.length == matrix[i].length
1 <= n <= 100
-100 <= matrix[i][j] <= 100

https://leetcode.cn/problems/minimum-falling-path-sum/
"""


class Solution:
    def minFallingPathSum(self, matrix: list[list[int]]) -> int:
        rows, cols = len(matrix), len(matrix[0])
        dp = {0: matrix[0]}
        for row in range(1, rows):
            dp[row] = [0] * cols
            for col in range(cols):
                candidates = (
                    dp[row - 1][col + i] for i in (-1, 0, 1) if col + i in range(cols)
                )
                dp[row][col] = min(candidates) + matrix[row][col]
        return min(dp[rows - 1])


if __name__ == "__main__":
    cases = [
        [[2, 1, 3], [6, 5, 4], [7, 8, 9]],  # 13
        [[-19, 57], [-40, -5]],  # -59
    ]
    for matrix in cases:
        print(Solution().minFallingPathSum(matrix))
