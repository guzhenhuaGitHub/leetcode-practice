"""
1004. 最大连续1的个数 III

给定一个二进制数组 nums 和一个整数 k，假设最多可以翻转 k 个 0 ，则返回执行操作后
数组中连续 1 的最大个数 。

示例 1：

输入：nums = [1,1,1,0,0,0,1,1,1,1,0], K = 2
输出：6
解释：[1,1,1,0,0,**1**,1,1,1,1,**1**]
粗体数字从 0 翻转到 1，最长的子数组长度为 6。

示例 2：

输入：nums = [0,0,1,1,0,0,1,1,1,0,1,1,0,0,0,1,1,1,1], K = 3
输出：10
解释：[0,0,1,1,**1**,**1**,1,1,1,**1**,1,1,0,0,0,1,1,1,1]
粗体数字从 0 翻转到 1，最长的子数组长度为 10。

提示：

1 <= nums.length <= 10^5
nums[i] 不是 0 就是 1
0 <= k <= nums.length

解题提示：

1. 有一点是肯定的：只有当翻转一个 0 能扩展现有的全 1 窗口时，我们才会翻转它。否则这样做没有意义，对吧？想想滑动窗口！
2. 既然我们知道这道题可以用滑动窗口来解决，不妨就朝这个方向寻找提示。基本上，在给定的窗口中，0 的个数永远不能 > K，对吧？
3. 本题没有固定大小的窗口。窗口大小可根据零的个数动态伸缩（实际上无需真正翻转这些零）。
4. 窗口的收缩或扩张取决于剩余可翻转的 0 的数量。

https://leetcode.cn/problems/max-consecutive-ones-iii/
"""


class Solution:
    def longestOnes(self, nums: list[int], k: int) -> int:
        left = flips = res = 0
        for right, num in enumerate(nums):
            if num == 0:
                flips += 1
            while flips > k:
                if nums[left] == 0:
                    flips -= 1
                left += 1
            res = max(res, right - left + 1)
        return res


if __name__ == "__main__":
    s = Solution()
    print(s.longestOnes(nums=[1, 1, 1, 0, 0, 0, 1, 1, 1, 1, 0], k=2))  # 6
    print(
        s.longestOnes(
            nums=[0, 0, 1, 1, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 0, 1, 1, 1, 1], k=3
        )
    )  # 10
    print(s.longestOnes(nums=[0], k=0))  # 0
