"""
1649. 通过指令创建有序数组
难度：困难

给你一个整数数组 instructions，你需要根据 instructions 中的元素创建一个有序数组。一开始你有一个空的数组 nums，你需要从左到右遍历 instructions 中的元素，将它们依次插入 nums 数组中。每一次插入操作的代价是以下两者的较小值：
- nums 中严格小于 instructions[i] 的数字数目。
- nums 中严格大于 instructions[i] 的数字数目。

比方说，如果要将 3 插入到 nums = [1,2,3,5]，那么插入操作的代价为 min(2, 1)（元素 1 和 2 小于 3，元素 5 大于 3），插入后 nums 变成 [1,2,3,3,5]。

请你返回将 instructions 中所有元素依次插入 nums 后的总最小代价。由于答案会很大，请将它对 10^9 + 7 取余后返回。

示例 1：
输入：instructions = [1,5,6,2]
输出：1
解释：一开始 nums = []。
插入 1，代价为 min(0, 0) = 0，现在 nums = [1]。
插入 5，代价为 min(1, 0) = 0，现在 nums = [1,5]。
插入 6，代价为 min(2, 0) = 0，现在 nums = [1,5,6]。
插入 2，代价为 min(1, 2) = 1，现在 nums = [1,2,5,6]。
总代价为 0 + 0 + 0 + 1 = 1。

示例 2：
输入：instructions = [1,2,3,6,5,4]
输出：3
解释：一开始 nums = []。
插入 1，代价为 min(0, 0) = 0，现在 nums = [1]。
插入 2，代价为 min(1, 0) = 0，现在 nums = [1,2]。
插入 3，代价为 min(2, 0) = 0，现在 nums = [1,2,3]。
插入 6，代价为 min(3, 0) = 0，现在 nums = [1,2,3,6]。
插入 5，代价为 min(3, 1) = 1，现在 nums = [1,2,3,5,6]。
插入 4，代价为 min(3, 2) = 2，现在 nums = [1,2,3,4,5,6]。
总代价为 0 + 0 + 0 + 0 + 1 + 2 = 3。

示例 3：
输入：instructions = [1,3,3,3,2,4,2,1,2]
输出：4
解释：一开始 nums = []。
插入 1，代价为 min(0, 0) = 0，现在 nums = [1]。
插入 3，代价为 min(1, 0) = 0，现在 nums = [1,3]。
插入 3，代价为 min(1, 0) = 0，现在 nums = [1,3,3]。
插入 3，代价为 min(1, 0) = 0，现在 nums = [1,3,3,3]。
插入 2，代价为 min(1, 3) = 1，现在 nums = [1,2,3,3,3]。
插入 4，代价为 min(5, 0) = 0，现在 nums = [1,2,3,3,3,4]。
插入 2，代价为 min(1, 4) = 1，现在 nums = [1,2,2,3,3,3,4]。
插入 1，代价为 min(0, 6) = 0，现在 nums = [1,1,2,2,3,3,3,4]。
插入 2，代价为 min(2, 4) = 2，现在 nums = [1,1,2,2,2,3,3,3,4]。
总代价为 0 + 0 + 0 + 0 + 1 + 0 + 1 + 0 + 2 = 4。

提示：
1 <= instructions.length <= 10^5
1 <= instructions[i] <= 10^5

解题提示：
1. 此题与求数组中的逆序对数量密切相关。
2. 如果我知道第 i 个元素的插入位置，就能计算出插入它的最小代价。

https://leetcode.cn/problems/create-sorted-array-through-instructions/
"""

from dataclasses import dataclass, field


@dataclass(slots=True)
class FenwickTree:
    _size: int
    _ary: list[int] = field(init=False)

    def __post_init__(self):
        self._ary = [0] * self._size

    def __len__(self) -> int:
        return self._size

    def update(self, i: int, val: int):
        pos = i
        while pos < len(self):
            self._ary[pos] += val
            pos += self._lowbit(pos)

    def prefix_sum(self, i: int) -> int:
        pos, res = i, 0
        while pos:
            res += self._ary[pos]
            pos -= self._lowbit(pos)
        return res

    def range_sum(self, i: int, j: int) -> int:
        if i > j:
            return 0
        return self.prefix_sum(j) - (self.prefix_sum(i - 1) if i > 0 else 0)

    def _lowbit(self, pos: int) -> int:
        return pos & (-pos)


class Solution:
    def createSortedArray(self, instructions: list[int]) -> int:
        max_val = max(instructions)
        ft = FenwickTree(max_val + 1)
        res = 0

        for num in instructions:
            res += min(
                ft.prefix_sum(num - 1) if num > 1 else 0,
                ft.range_sum(num + 1, max_val),
            )
            ft.update(num, 1)

        return res % (10**9 + 7)


if __name__ == "__main__":
    MIN_VALUE = 1
    MAX_VALUE = 10**5
    MAX_SIZE = 10**5
    cases = [
        [1, 5, 6, 2],  # 1
        [1, 2, 3, 6, 5, 4],  # 3
        [1, 3, 3, 3, 2, 4, 2, 1, 2],  # 4
        [MIN_VALUE] * (MAX_SIZE // 4)
        + [MAX_VALUE] * (MAX_SIZE // 4)
        + [MAX_VALUE // 2] * (MAX_SIZE // 2),  # 249999993
    ]
    for instructions in cases:
        print(Solution().createSortedArray(instructions))
