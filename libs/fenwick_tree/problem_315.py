"""
315. 计算右侧小于当前元素的个数
难度：困难

给你一个整数数组 nums，按要求返回一个新数组 counts。数组 counts 有该性质：counts[i] 的值是 nums[i] 右侧小于 nums[i] 的元素的数量。

示例 1：
输入：nums = [5,2,6,1]
输出：[2,1,1,0]
解释：
5 的右侧有 2 个更小的元素 (2 和 1)
2 的右侧仅有 1 个更小的元素 (1)
6 的右侧有 1 个更小的元素 (1)
1 的右侧有 0 个更小的元素

示例 2：
输入：nums = [-1]
输出：[0]

示例 3：
输入：nums = [-1,-1]
输出：[0,0]

提示：
1 <= nums.length <= 10^5
-10^4 <= nums[i] <= 10^4

https://leetcode.cn/problems/count-of-smaller-numbers-after-self/
"""

from dataclasses import dataclass, field


@dataclass(slots=True)
class FenwickTree:
    size: int
    _ary: list[int] = field(init=False)

    def __post_init__(self):
        self._ary = [0] * self.size

    def __len__(self) -> int:
        return self.size

    def update(self, i: int, val: int):
        pos = i
        while pos < len(self):
            self._ary[pos] += val
            pos += self._lowbit(pos)

    def prefix_sum(self, i: int) -> int:
        res, pos = 0, i
        while pos:
            res += self._ary[pos]
            pos -= self._lowbit(pos)
        return res

    def _lowbit(self, pos: int) -> int:
        return pos & (-pos)


class Solution:
    def countSmaller(self, nums: list[int]) -> list[int]:
        SIZE = 10**4 * 2 + 1
        counts = [0] * len(nums)
        ft = FenwickTree(SIZE)

        for i in reversed(range(len(nums))):
            num = nums[i]
            idx = self._index(num)
            counts[i] = ft.prefix_sum(idx - 1)
            ft.update(idx, 1)

        return counts

    def _index(self, num: int) -> int:
        return 10**4 + 1 + num


if __name__ == "__main__":
    cases = [
        [5, 2, 6, 1],  # [2,1,1,0]
        [-1],  # [0]
        [-1, -1],  # [0,0]
    ]
    for nums in cases:
        print(Solution().countSmaller(nums))
