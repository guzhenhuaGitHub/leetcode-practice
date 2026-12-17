"""
2597. 美丽子集的数目
难度：中等

给你一个由正整数组成的数组 nums 和一个正整数 k。

如果 nums 的子集中，任意两个整数的绝对差均不等于 k，则认为该子数组是一个美丽子集。

返回数组 nums 中非空且美丽的子集数目。

nums 的子集定义为：可以经由 nums 删除某些元素（也可能不删除）得到的一个数组。只有在删除元素时选择的索引不同的情况下，两个子集才会被视作是不同的子集。

示例 1：
输入：nums = [2,4,6], k = 2
输出：4
解释：数组 nums 中的美丽子集有：[2], [4], [6], [2, 6]。
可以证明数组 [2,4,6] 中只存在 4 个美丽子集。

示例 2：
输入：nums = [1], k = 1
输出：1
解释：数组 nums 中的美丽数组有：[1]。
可以证明数组 [1] 中只存在 1 个美丽子集。

提示：
1 <= nums.length <= 18
1 <= nums[i], k <= 1000

解题提示：
1. 对数组 nums 排序，并创建一个大小为 nums[i] 的数组 cnt。
2. 使用回溯生成所有美丽子集。如果 cnt[nums[i] - k] 为正数，则不可能将 nums[i] 加入子集，直接移动到下一个下标。否则，也可以将 nums[i] 加入子集，此时将 cnt[nums[i]] 加一，并移动到下一个下标。
3. 进阶：你能在 O(n log n) 时间内解决这个问题吗？

https://leetcode.cn/problems/the-number-of-beautiful-subsets/
"""

from collections import Counter


class Solution:
    def beautifulSubsets(self, nums: list[int], k: int) -> int:
        return self.back_tracking(Counter(), nums, 0, k) - 1

    def back_tracking(self, used: Counter[int], nums: list[int], i: int, k: int) -> int:
        if i == len(nums):
            return 1

        head = nums[i]

        res = 0

        used[head] += 1
        if not (used[head + k] or used[head - k]):
            res += self.back_tracking(used, nums, i + 1, k)
        used[head] -= 1

        res += self.back_tracking(used, nums, i + 1, k)
        return res


if __name__ == "__main__":
    cases = [
        ([2, 4, 6], 2),  # 4
        ([1], 1),  # 1
        (list(range(1, 19)), 1),  # 6764
        (list(range(1, 19)), 1000),  # 262143
    ]
    for nums, k in cases:
        print(Solution().beautifulSubsets(nums, k))
