"""
2426. 满足不等式的数对数目
难度：困难

给你两个下标从 0 开始的整数数组 nums1 和 nums2 ，两个数组的大小都为 n ，
同时给你一个整数 diff ，统计满足以下条件的数对 (i, j) ：

- 0 <= i < j <= n - 1 且
- nums1[i] - nums1[j] <= nums2[i] - nums2[j] + diff.

请你返回满足条件的数对数目。

示例 1：
输入：nums1 = [3,2,5], nums2 = [2,2,1], diff = 1
输出：3
解释：
总共有 3 个满足条件的数对：
1. i = 0, j = 1：3 - 2 <= 2 - 2 + 1 。因为 i < j 且 1 <= 1 ，这个数对满足条件。
2. i = 0, j = 2：3 - 5 <= 2 - 1 + 1 。因为 i < j 且 -2 <= 2 ，这个数对满足条件。
3. i = 1, j = 2：2 - 5 <= 2 - 1 + 1 。因为 i < j 且 -3 <= 2 ，这个数对满足条件。
所以，我们返回 3 。

示例 2：
输入：nums1 = [3,-1], nums2 = [-2,2], diff = -1
输出：0
解释：
没有满足条件的任何数对，所以我们返回 0 。

提示：
n == nums1.length == nums2.length
2 <= n <= 10^5
-10^4 <= nums1[i], nums2[i] <= 10^4
-10^4 <= diff <= 10^4

解题提示：
1. 尝试对等式进行变形。
2. 将方程适当变形后，思考如何利用线段树或树状数组求解。
3. 从后往前遍历数组。

https://leetcode.cn/problems/number-of-pairs-satisfying-inequality/
"""

from bisect import bisect_left
from dataclasses import dataclass, field


@dataclass(slots=True)
class FenwickTree:
    n: int
    _tree: list[int] = field(init=False)

    def __post_init__(self):
        self._tree = [0] * self.n

    def update(self, pos: int, val: int):
        while pos < self.n:
            self._tree[pos] += val
            pos += pos & -pos

    def prefix_sum(self, pos: int) -> int:
        res = 0
        while pos:
            res += self._tree[pos]
            pos -= pos & -pos
        return res

    def range_sum(self, start: int, end: int) -> int:
        if start > end:
            return 0
        return self.prefix_sum(min(end, self.n - 1)) - (
            self.prefix_sum(start - 1) if start > 0 else 0
        )


class Solution:
    def numberOfPairs(self, nums1: list[int], nums2: list[int], diff: int) -> int:
        if len(nums1) < 2:
            return 0

        vals = sorted(set(nums2[i] - nums1[i] for i in range(len(nums1))))
        ft = FenwickTree(len(vals) + 1)

        res = 0
        for i in range(len(nums1)):
            res += ft.range_sum(bisect_left(vals, nums2[i] - nums1[i] - diff) + 1, len(vals))
            ft.update(bisect_left(vals, nums2[i] - nums1[i]) + 1, 1)

        return res


if __name__ == "__main__":
    cases = [
        ([3, 2, 5], [2, 2, 1], 1),  # 3
        ([3, -1], [-2, 2], -1),  # 0
    ]
    for nums1, nums2, diff in cases:
        print(Solution().numberOfPairs(nums1, nums2, diff))
