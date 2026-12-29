"""
3187. 数组中的峰值
难度：困难

数组 arr 中大于前面和后面相邻元素的元素被称为峰值元素。

给你一个整数数组 nums 和一个二维整数数组 queries。

你需要处理以下两种类型的操作：
- queries[i] = [1, l_i, r_i]，求出子数组 nums[l_i..r_i] 中峰值元素的数目。
- queries[i] = [2, index_i, val_i]，将 nums[index_i] 变为 val_i。

请你返回一个数组 answer，它依次包含每一个第一种操作的答案。

注意：
- 子数组中第一个和最后一个元素都不是峰值元素。

示例 1：
输入：nums = [3,1,4,2,5], queries = [[2,3,4],[1,0,4]]
输出：[0]
解释：
第一个操作：我们将 nums[3] 变为 4，nums 变为 [3,1,4,4,5]。
第二个操作：[3,1,4,4,5] 中峰值元素的数目为 0。

示例 2：
输入：nums = [4,1,4,2,1,5], queries = [[2,2,4],[1,0,2],[1,0,4]]
输出：[0,1]
解释：
第一个操作：nums[2] 变为 4，它已经是 4 了，所以保持不变。
第二个操作：[4,1,4] 中峰值元素的数目为 0。
第三个操作：第二个 4 是 [4,1,4,2,1] 中的峰值元素。

提示：
3 <= nums.length <= 10^5
1 <= nums[i] <= 10^5
1 <= queries.length <= 10^5
queries[i][0] == 1 或者 queries[i][0] == 2
对于所有的 i，都有：
- queries[i][0] == 1：0 <= queries[i][1] <= queries[i][2] <= nums.length - 1
- queries[i][0] == 2：0 <= queries[i][1] <= nums.length - 1, 1 <= queries[i][2] <= 10^5

解题提示：
1. 令 p[i] 表示 nums[i] 是否为原数组中的峰值，即 p[i] = nums[i] > nums[i - 1] && nums[i] > nums[i + 1]。
2. 更新 nums[i] 只会影响 p[i]、p[i - 1] 和 p[i + 1]。我们可以在常数时间内重新计算这三个值。
3. [li, ri] 的答案为 p[li + 1] + p[li + 2] + … + p[ri - 1]（注意不包含 li 和 ri）。
4. 使用线段树或树状数组等数据结构来高效维护子数组和。

https://leetcode.cn/problems/peaks-in-array/
"""

from collections.abc import Iterable
from dataclasses import InitVar, dataclass, field


@dataclass(slots=True)
class FenwickTree:
    peeks: InitVar[Iterable[int]]
    _ary: list[int] = field(init=False)

    def __post_init__(self, peeks: Iterable[int]):
        self._ary = [i for i in peeks]
        for i in range(len(self)):
            if (j := i + self._lowbit(i)) >= len(self):
                continue
            self._ary[j] += self._ary[i]

    def __len__(self):
        return len(self._ary)

    def update(self, i: int, val: int):
        pos = i
        while pos < len(self):
            self._ary[pos] += val
            pos += self._lowbit(pos)

    def prefix_sum(self, i: int) -> int:
        ans, pos = 0, i
        while pos:
            ans += self._ary[pos]
            pos -= self._lowbit(pos)
        return ans

    def range_sum(self, i: int, j: int) -> int:
        if i > j:
            return 0
        return self.prefix_sum(j) - (self.prefix_sum(i - 1) if i >= 1 else 0)

    def _lowbit(self, i: int) -> int:
        return i & (-i)


class Solution:
    def countOfPeaks(self, nums: list[int], queries: list[list[int]]) -> list[int]:
        peaks = [self._is_peak(nums, i) for i in range(len(nums))]
        ft = FenwickTree(peaks)

        res = []
        for query in queries:
            if query[0] == 1:
                l_i, r_i = query[1], query[2]
                res.append(ft.range_sum(l_i + 1, r_i - 1))
            elif query[0] == 2:
                index_i, val_i = query[1], query[2]
                if val_i == nums[index_i]:
                    continue
                nums[index_i] = val_i
                for i in (index_i - 1, index_i, index_i + 1):
                    if 0 <= i < len(nums) and (peak := self._is_peak(nums, i)) != peaks[i]:
                        ft.update(i, peak - peaks[i])
                        peaks[i] = peak
        return res

    def _is_peak(self, nums: list[int], index: int) -> int:
        if index <= 0 or index >= len(nums) - 1:
            return 0
        return 1 if nums[index] > nums[index - 1] and nums[index] > nums[index + 1] else 0


if __name__ == "__main__":
    cases = [
        ([3, 1, 4, 2, 5], [[2, 3, 4], [1, 0, 4]]),  # [0]
        ([4, 1, 4, 2, 1, 5], [[2, 2, 4], [1, 0, 2], [1, 0, 4]]),  # [0,1]
        ([100000, 100000, 100000], [[2, 0, 1], [2, 2, 1], [1, 0, 2]]),  # [1]
        ([3, 1, 4, 2, 5], [[2, 3, 4], [1, 0, 4]]),  # [0]
    ]
    for nums, queries in cases:
        print(Solution().countOfPeaks(nums, queries))
