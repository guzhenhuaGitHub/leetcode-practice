"""
862. 和至少为 K 的最短子数组

给你一个整数数组 nums 和一个整数 k ，找出 nums 中和至少为 k 的最短非空子数组，
并返回该子数组的长度。如果不存在这样的子数组，返回 -1 。

子数组是数组中连续的一部分。

示例 1：

输入：nums = [1], k = 1
输出：1

示例 2：

输入：nums = [1,2], k = 4
输出：-1

示例 3：

输入：nums = [2,-1,2], k = 3
输出：3

提示：

1 <= nums.length <= 10^5
-10^5 <= nums[i] <= 10^5
1 <= k <= 10^9

https://leetcode.cn/problems/shortest-subarray-with-sum-at-least-k/
"""

from collections import deque
from itertools import accumulate


class Solution:
    def shortestSubarray(self, nums: list[int], k: int) -> int:
        sums = list(accumulate(nums, initial=0))
        queue: deque[int] = deque()
        best = len(nums) + 1
        for right, _ in enumerate(sums):
            while queue and sums[right] - sums[queue[0]] >= k:
                left = queue.popleft()
                best = min(best, right - left)

            while queue and sums[queue[-1]] >= sums[right]:
                queue.pop()

            queue.append(right)

        return best if best <= len(nums) else -1


if __name__ == "__main__":
    s = Solution()
    print(s.shortestSubarray(nums=[1], k=1))
