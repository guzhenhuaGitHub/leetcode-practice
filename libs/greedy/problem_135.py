"""
135. 分发糖果

n 个孩子站成一排。

给你一个整数数组 ratings 表示每个孩子的评分。

你需要按照以下要求，给这些孩子分发糖果：

- 每个孩子至少分配到 1 个糖果。
- 相邻两个孩子中，评分更高的那个会获得更多的糖果。

请你给每个孩子分发糖果，计算并返回需要准备的最少糖果数目。

示例 1：

输入：ratings = [1,0,2]
输出：5
解释：你可以分别给第一个、第二个、第三个孩子分发 2、1、2 颗糖果。

示例 2：

输入：ratings = [1,2,2]
输出：4
解释：你可以分别给第一个、第二个、第三个孩子分发 1、2、1 颗糖果。
     第三个孩子只得到 1 颗糖果，这满足题面中的两个条件。

提示：

1 <= n == ratings.length <= 5 * 10^4
0 <= ratings[i] <= 5 * 10^4

https://leetcode.cn/problems/candy/
"""


class Solution:
    def candy(self, ratings: list[int]) -> int:
        res = ncrs = dcrs = 0
        for i in range(1, len(ratings)):
            delta = ratings[i - 1] - ratings[i]
            if delta < 0:
                if dcrs:
                    ncrs = 0
                ncrs += 1
                res += ncrs
                dcrs = 0
            elif delta > 0:
                dcrs += 1
                res += dcrs
                if ncrs >= dcrs:
                    res -= 1
                if ncrs == dcrs:
                    ncrs = 0
            else:
                ncrs = dcrs = 0
        return res + len(ratings)


if __name__ == "__main__":
    cases = [
        [1, 0, 2],  # 5
        [1, 2, 2],  # 4
        [1, 2, 3, 2, 1],  # 9
        [2, 1, 1, 0],  # 6
        [0, 5 * 10**5] * (5 * 10**4 // 2),  # 75000
        [0, 1, 2, 0, 1],  # 9
    ]
    s = Solution()
    for case in cases:
        print(s.candy(case))
