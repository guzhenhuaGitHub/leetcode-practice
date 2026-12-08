"""
907. 子数组的最小值之和

给定一个整数数组 arr，找到 min(b) 的总和，其中 b 的范围为 arr 的每个（连续）子数组。

由于答案可能很大，因此返回答案模 10^9 + 7。

示例 1：

输入：arr = [3,1,2,4]
输出：17
解释：
子数组为 [3]，[1]，[2]，[4]，[3,1]，[1,2]，[2,4]，[3,1,2]，[1,2,4]，[3,1,2,4]。
最小值为 3，1，2，4，1，1，2，1，1，1，和为 17。

示例 2：

输入：arr = [11,81,94,43,3]
输出：444

提示：

1 <= arr.length <= 3 * 10^4
1 <= arr[i] <= 3 * 10^4

官方解题提示：无。

https://leetcode.cn/problems/sum-of-subarray-minimums/
"""


class Solution:
    def sumSubarrayMins(self, arr: list[int]) -> int:
        res = 0
        stack = []
        for i, num in enumerate(arr + [-1]):
            while stack and arr[stack[-1]] >= num:
                min_idx = stack.pop()
                val = arr[min_idx]
                left = min_idx - (stack[-1] if stack else -1)
                right = i - min_idx
                res += val * left * right
            stack.append(i)

        return res % (10**9 + 7)


if __name__ == "__main__":
    s = Solution()
    print(s.sumSubarrayMins([3, 1, 2, 4]))  # 17
    print(s.sumSubarrayMins([11, 81, 94, 43, 3]))  # 444
