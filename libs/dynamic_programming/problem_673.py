"""
673. 最长递增子序列的个数
难度：中等

给定一个未排序的整数数组 nums，返回最长递增子序列的个数。

注意 这个数列必须是 严格 递增的。

示例 1:
输入: [1,3,5,4,7]
输出: 2
解释: 有两个最长递增子序列，分别是 [1, 3, 4, 7] 和[1, 3, 5, 7]。

示例 2:
输入: [2,2,2,2,2]
输出: 5
解释: 最长递增子序列的长度是1，并且存在5个子序列的长度为1，因此输出5。

提示:
1 <= nums.length <= 2000
-10^6 <= nums[i] <= 10^6

https://leetcode.cn/problems/number-of-longest-increasing-subsequence/
"""


class Solution:
    def findNumberOfLIS(self, nums: list[int]) -> int:
        length, count = [1] * len(nums), [1] * len(nums)
        for i in range(len(nums)):
            for j in range(i):
                if nums[j] < nums[i]:
                    curr_length = length[j] + 1
                    if curr_length > length[i]:
                        length[i] = curr_length
                        count[i] = count[j]
                    elif curr_length == length[i]:
                        count[i] += count[j]
        max_length = max(length)
        return sum(
            seqc for seql, seqc in zip(length, count, strict=True) if seql == max_length
        )


if __name__ == "__main__":
    cases = [
        [1, 3, 5, 4, 7],  # 2
        [2, 2, 2, 2, 2],  # 5
        [1, 1, 1, 2, 2, 2, 3, 3, 3],  # 27
    ]
    for nums in cases:
        print(Solution().findNumberOfLIS(nums))
