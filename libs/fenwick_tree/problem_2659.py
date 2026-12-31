"""
2659. 将数组清空
难度：困难

给你一个包含若干互不相同整数的数组 nums ，你需要执行以下操作直到数组为空：
- 如果数组中第一个元素是当前数组中的最小值，则删除它。
- 否则，将第一个元素移动到数组的末尾。

请你返回需要多少个操作使 nums 为空。

示例 1：
输入：nums = [3,4,-1]
输出：5
Operation | Array
1 | [4, -1, 3]
2 | [-1, 3, 4]
3 | [3, 4]
4 | [4]
5 | []

示例 2：
输入：nums = [1,2,4,3]
输出：5
Operation | Array
1 | [2, 4, 3]
2 | [4, 3]
3 | [3, 4]
4 | [4]
5 | []

示例 3：
输入：nums = [1,2,3]
输出：3
Operation | Array
1 | [2, 3]
2 | [3]
3 | []

提示：
1 <= nums.length <= 10^5
-10^9 <= nums[i] <= 10^9
nums 中的元素互不相同。

解题提示：
1. 理解从数组中移除索引的顺序。
2. 无需真正删除或移动元素，只需关注数组的有效长度。
3. 移除一个下标后，思考移动到下一个下标需要多少步。
4. 使用合适的数据结构来加速计算。

https://leetcode.cn/problems/make-array-empty/
"""

from dataclasses import dataclass, field


@dataclass(slots=True)
class FenwickTree:
    _n: int
    _tree: list[int] = field(init=False)

    def __post_init__(self):
        self._tree = [0] * self._n

    def update(self, pos: int, val: int):
        while pos < self._n:
            self._tree[pos] += val
            pos += pos & -pos

    def prefix_sum(self, pos: int):
        res = 0
        while pos:
            res += self._tree[pos]
            pos -= pos & -pos
        return res

    def range_sum(self, start: int, end: int) -> int:
        if start > end:
            return 0
        return self.prefix_sum(min(end, self._n - 1)) - (
            self.prefix_sum(start - 1) if start > 0 else 0
        )


class Solution:
    def countOperationsToEmptyArray(self, nums: list[int]) -> int:
        max_pos = len(nums)
        ft = FenwickTree(max_pos + 1)
        mins = sorted(nums)
        indices = {num: i for i, num in enumerate(nums)}
        for i in range(len(nums)):
            ft.update(i + 1, 1)

        res = 0
        prev_pos = 1
        for num in mins:
            pos = indices[num] + 1
            res += (
                ft.range_sum(prev_pos, pos)
                if prev_pos <= pos
                else ft.range_sum(prev_pos, max_pos) + ft.prefix_sum(pos)
            )
            ft.update(pos, -1)
            prev_pos = pos
        return res


if __name__ == "__main__":
    cases = [
        [3, 4, -1],  # 5
        [1, 2, 4, 3],  # 5
        [1, 2, 3],  # 3
        [0, -1, 1],  # 5
    ]
    for nums in cases:
        print(Solution().countOperationsToEmptyArray(nums))
