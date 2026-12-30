"""
327. 区间和的个数
难度：困难

给你一个整数数组 nums 以及两个整数 lower 和 upper 。求数组中，值位于范围
[lower, upper] （包含 lower 和 upper）之内的区间和的个数。

区间和 S(i, j) 表示在 nums 中，位置从 i 到 j 的元素之和，包含 i 和 j (i ≤ j)。

示例 1：
输入：nums = [-2,5,-1], lower = -2, upper = 2
输出：3
解释：存在三个区间：[0,0]、[2,2] 和 [0,2] ，对应的区间和分别是：-2 、-1 、2 。

示例 2：
输入：nums = [0], lower = 0, upper = 0
输出：1

提示：
1 <= nums.length <= 10^5
-2^31 <= nums[i] <= 2^31 - 1
-10^5 <= lower <= upper <= 10^5
题目数据保证答案是一个 32 位的整数

https://leetcode.cn/problems/count-of-range-sum/
"""

from bisect import bisect_left, bisect_right
from dataclasses import dataclass, field
from itertools import accumulate


@dataclass(slots=True)
class FenwickTree:
    n: int
    _tree: list[int] = field(init=False)

    def __post_init__(self):
        self._tree = [0] * self.n

    def update(self, pos: int, val: int):
        while pos < self.n:
            self._tree[pos] += val
            pos += self._lsb(pos)

    def prefix_sum(self, pos: int) -> int:
        res = 0
        while pos:
            res += self._tree[pos]
            pos -= self._lsb(pos)
        return res

    def range_sum(self, start: int, end: int) -> int:
        if start > end:
            return 0
        return self.prefix_sum(min(end, self.n - 1)) - (
            self.prefix_sum(start - 1) if start > 0 else 0
        )

    def _lsb(self, pos: int) -> int:
        return pos & -pos


class Solution:
    def countRangeSum(self, nums: list[int], lower: int, upper: int) -> int:
        sums = list(accumulate(nums, initial=0))
        uniq_sums = list(sorted(dict.fromkeys(sums)))
        indicies = {num: i + 1 for i, num in enumerate(uniq_sums)}
        ft = FenwickTree(len(uniq_sums) + 1)
        res = 0

        for num in sums:
            res += ft.range_sum(
                bisect_left(uniq_sums, num - upper) + 1,
                bisect_right(uniq_sums, num - lower),
            )
            ft.update(indicies[num], 1)

        return res


if __name__ == "__main__":
    cases = [
        ([-2, 5, -1], -2, 2),  # 3
        ([0], 0, 0),  # 1
    ]
    for nums, lower, upper in cases:
        print(Solution().countRangeSum(nums, lower, upper))
