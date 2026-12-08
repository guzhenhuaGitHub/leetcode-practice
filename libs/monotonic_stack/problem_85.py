"""
85. 最大矩形

给定一个仅包含 0 和 1 、大小为 rows x cols 的二维二进制矩阵，找出只包含 1 的最大矩形，并返回其面积。

示例 1：

https://pic.leetcode.cn/1722912576-boIxpm-image.png

输入：matrix = [["1","0","1","0","0"],["1","0","1","1","1"],["1","1","1","1","1"],["1","0","0","1","0"]]
输出：6
解释：最大矩形如上图所示。

示例 2：

输入：matrix = [["0"]]
输出：0

示例 3：

输入：matrix = [["1"]]
输出：1

提示：

rows == matrix.length
cols == matrix[0].length
1 <= rows, cols <= 200
matrix[i][j] 为 '0' 或 '1'

官方解题提示：无。

https://leetcode.cn/problems/maximal-rectangle/
"""


class Solution:
    def maximalRectangle(self, matrix: list[list[str]]) -> int:
        rows, cols = len(matrix), len(matrix[0])
        height_matrix = [[0] * cols for _ in range(rows)]
        for row in range(rows):
            for col in range(cols):
                match matrix[row][col]:
                    case "1":
                        height_matrix[row][col] = (
                            height_matrix[row - 1][col] + 1
                            if matrix[row - 1][col] == "1"
                            else 1
                        )
                    case "0":
                        height_matrix[row][col] = 0

        res = 0
        for row in range(rows):
            stack = []
            heights = height_matrix[row] + [-1]
            for i, height in enumerate(heights):
                while stack and heights[stack[-1]] > height:
                    _height = heights[stack.pop()]
                    _left, _right = stack[-1] if stack else -1, i - 1
                    res = max(res, _height * (_right - _left))
                stack.append(i)
        return res


if __name__ == "__main__":
    solution = Solution()
    print(
        solution.maximalRectangle([
            ["1", "0", "1", "0", "0"],
            ["1", "0", "1", "1", "1"],
            ["1", "1", "1", "1", "1"],
            ["1", "0", "0", "1", "0"],
        ])
    )  # 6
    print(solution.maximalRectangle([["0"]]))  # 0
    print(solution.maximalRectangle([["1"]]))  # 1
