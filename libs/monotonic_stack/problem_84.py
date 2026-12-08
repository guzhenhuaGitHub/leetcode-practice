"""
84. 柱状图中最大的矩形

给定 n 个非负整数，用来表示柱状图中各个柱子的高度。每个柱子彼此相邻，且宽度为 1 。

求在该柱状图中，能够勾勒出来的矩形的最大面积。

示例 1:

https://assets.leetcode.com/uploads/2021/01/04/histogram.jpg

输入：heights = [2,1,5,6,2,3]
输出：10
解释：最大的矩形为图中红色区域，面积为 10

示例 2：

https://assets.leetcode.com/uploads/2021/01/04/histogram-1.jpg

输入： heights = [2,4]
输出： 4

提示：

1 <= heights.length <= 10^5
0 <= heights[i] <= 10^4

官方解题提示：无。

https://leetcode.cn/problems/largest-rectangle-in-histogram/
"""


class Solution:
    def largestRectangleArea(self, heights: list[int]) -> int:
        res = 0
        stack: list[int] = []
        for i, height in enumerate(heights + [-1]):
            while stack and heights[stack[-1]] > height:
                _height = heights[stack.pop()]
                _left, _right = stack[-1] if stack else -1, i - 1
                res = max(res, _height * (_right - _left))
            stack.append(i)
        return res


if __name__ == "__main__":
    solution = Solution()
    print(solution.largestRectangleArea([2, 1, 5, 6, 2, 3]))  # 10
    print(solution.largestRectangleArea([2, 4]))  # 4
    print(solution.largestRectangleArea([2, 1, 2]))  # 3
    print(solution.largestRectangleArea([10000]))  # 10000
