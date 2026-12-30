"""
493. 翻转对
难度：困难

给定一个数组 nums，如果 i < j 且 nums[i] > 2*nums[j] 我们就将 (i, j) 称作一个重要翻转对。

你需要返回给定数组中的重要翻转对的数量。

示例 1：
输入：[1,3,2,3,1]
输出：2

示例 2：
输入：[2,4,3,5,1]
输出：3

注意：
1. 给定数组的长度不会超过 50000。
2. 输入数组中的所有数字都在 32 位整数的表示范围内。

解题提示：
1. 尝试使用归并排序的思想。
2. 将数组分成两部分并分别排序。
3. 对于第一部分中的每个整数，统计第二部分中满足条件的整数个数。可以使用指针来辅助计数。

https://leetcode.cn/problems/reverse-pairs/
"""

from dataclasses import dataclass, field


@dataclass(slots=True)
class FenwickTree:
    _size: int
    _ary: list[int] = field(init=False)

    def __post_init__(self):
        self._ary = [0] * self._size

    def update(self, pos: int, val: int):
        while pos < self._size:
            self._ary[pos] += val
            pos += self._lsb(pos)

    def prefix_sum(self, pos: int):
        res = 0
        while pos:
            res += self._ary[pos]
            pos -= self._lsb(pos)
        return res

    def range_sum(self, start: int, end: int) -> int:
        if start > end:
            return 0
        return self.prefix_sum(end) - (self.prefix_sum(start - 1) if start > 0 else 0)

    def _lsb(self, pos: int) -> int:
        return pos & -pos


class Solution:
    def reversePairs(self, nums: list[int]) -> int:
        if len(nums) < 2:
            return 0
        uniq_nums = sorted(dict.fromkeys(nums))
        indices = {num: i + 1 for i, num in enumerate(uniq_nums)}
        ft = FenwickTree(len(indices) + 1)
        res = 0
        cache = {}
        for num in nums:
            if num not in cache:
                cache[num] = self._find_start(uniq_nums, num * 2, 0, len(uniq_nums))
            res += ft.range_sum(cache[num] + 1, indices[uniq_nums[-1]])
            ft.update(indices[num], 1)
        return res

    def _find_start(self, uniq_nums: list[int], num: int, start: int, end: int) -> int:
        if start == end:
            return start

        mid = (start + end) // 2
        if uniq_nums[mid] <= num:
            return self._find_start(uniq_nums, num, mid + 1, end)
        else:
            return self._find_start(uniq_nums, num, start, mid)


if __name__ == "__main__":
    cases = [
        [1, 3, 2, 3, 1],  # 2
        [2, 4, 3, 5, 1],  # 3
        [0, 0],  # 0
        [-1, -1],  # 1
        [2_147_483_647, -2_147_483_648],  # 1
    ]
    for nums in cases:
        print(Solution().reversePairs(nums))
