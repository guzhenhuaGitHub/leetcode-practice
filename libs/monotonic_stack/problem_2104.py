"""
2104. 子数组范围和

给你一个整数数组 nums。nums 中，子数组的范围是子数组中最大元素和最小元素的差值。

返回 nums 中所有子数组范围的和。

子数组是数组中一个连续非空的元素序列。

示例 1：

输入：nums = [1,2,3]
输出：4
解释：nums 的 6 个子数组如下所示：
[1]，范围 = 最大 - 最小 = 1 - 1 = 0
[2]，范围 = 2 - 2 = 0
[3]，范围 = 3 - 3 = 0
[1,2]，范围 = 2 - 1 = 1
[2,3]，范围 = 3 - 2 = 1
[1,2,3]，范围 = 3 - 1 = 2
所有范围的和是 0 + 0 + 0 + 1 + 1 + 2 = 4

示例 2：

输入：nums = [1,3,3]
输出：4
解释：nums 的 6 个子数组如下所示：
[1]，范围 = 最大 - 最小 = 1 - 1 = 0
[3]，范围 = 3 - 3 = 0
[3]，范围 = 3 - 3 = 0
[1,3]，范围 = 3 - 1 = 2
[3,3]，范围 = 3 - 3 = 0
[1,3,3]，范围 = 3 - 1 = 2
所有范围的和是 0 + 0 + 0 + 2 + 0 + 2 = 4

示例 3：

输入：nums = [4,-2,-3,4,1]
输出：59
解释：nums 中所有子数组范围的和是 59

提示：

1 <= nums.length <= 1000
-10^9 <= nums[i] <= 10^9

进阶：你可以设计一种时间复杂度为 O(n) 的解决方案吗？

官方解题提示：

1. 你能利用较小子数组的最大值/最小值，推导出特定子数组的最大值/最小值吗？
2. 注意，从下标 i 到 j 的子数组的最大值，等于（从下标 i 到 j-1 的子数组的最大值）与 nums[j] 中的较大者。

https://leetcode.cn/problems/sum-of-subarray-ranges/
"""

from collections.abc import Callable


class Solution:
    def subArrayRanges(self, nums: list[int]) -> int:
        extreme = 10**9
        mins = self.sumSubarrayMinsOrMaxs(nums, lambda a, b: a < b, -extreme - 1)
        maxs = self.sumSubarrayMinsOrMaxs(nums, lambda a, b: a > b, extreme + 1)
        return maxs - mins

    def sumSubarrayMinsOrMaxs(
        self, nums: list[int], compare: Callable[[int, int], bool], extreme: int
    ) -> int:
        stack: list[int] = []
        sum = 0
        for i, num in enumerate(nums + [extreme]):
            while stack and not compare(nums[stack[-1]], num):
                mid_i = stack.pop()
                val = nums[mid_i]
                left, right = mid_i - (stack[-1] if stack else -1), i - mid_i
                sum += val * left * right
            stack.append(i)
        return sum


if __name__ == "__main__":
    solution = Solution()
    print(solution.subArrayRanges([1, 2, 3]))  # 4
    print(solution.subArrayRanges([1, 3, 3]))  # 4
    print(solution.subArrayRanges([4, -2, -3, 4, 1]))  # 59
