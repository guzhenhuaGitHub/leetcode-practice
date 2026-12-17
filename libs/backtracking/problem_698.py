"""
698. 划分为k个相等的子集
难度：中等

给定一个整数数组 nums 和一个正整数 k，找出是否有可能把这个数组分成 k 个非空子集，其总和都相等。

示例 1：
输入：nums = [4, 3, 2, 3, 5, 2, 1], k = 4
输出：True
说明：有可能将其分成 4 个子集（5），（1,4），（2,3），（2,3）等于总和。

示例 2:
输入: nums = [1,2,3,4], k = 3
输出: false

提示：
1 <= k <= len(nums) <= 16
0 < nums[i] < 10000
每个元素的频率在 [1,4] 范围内

解题提示：
1. 我们可以确定每个子集的目标和。然后进行递归搜索，在每次调用函数时，决定将下一个值放入哪个子集。

https://leetcode.cn/problems/partition-to-k-equal-sum-subsets/
"""


class Solution:
    def canPartitionKSubsets(self, nums: list[int], k: int) -> bool:
        if (
            (length := len(nums)) < k
            or (total := sum(nums)) % k
            or max(nums) > (subset_sum := total // k)
        ):
            return False
        return self._back_tracking(nums, 2**length - 1, subset_sum, {0: 0}) == 0

    def _back_tracking(
        self, nums: list[int], mask: int, subset_sum: int, dp: dict[int, int]
    ) -> int:
        if mask in dp:
            return dp[mask]

        for i in range(len(nums)):
            if (
                not (mask & (1 << i))
                or (edge := self._back_tracking(nums, mask ^ (1 << i), subset_sum, dp)) == -1
                or (new_edge := edge + nums[i]) > subset_sum
            ):
                continue
            dp[mask] = new_edge % subset_sum
            return dp[mask]

        dp[mask] = -1
        return dp[mask]


if __name__ == "__main__":
    cases = [
        ([4, 3, 2, 3, 5, 2, 1], 4),  # True
        ([1, 2, 3, 4], 3),  # False
        ([1], 1),  # True
        (
            [
                780,
                935,
                2439,
                444,
                513,
                1603,
                504,
                2162,
                432,
                110,
                1856,
                575,
                172,
                367,
                288,
                316,
            ],
            4,
        ),  # True
    ]
    for nums, k in cases:
        print(Solution().canPartitionKSubsets(nums, k))
