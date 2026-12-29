"""
952. 按公因数计算最大组件大小
难度：困难

给定一个由不同正整数的组成的非空数组 nums ，考虑下面的图：

- 有 nums.length 个节点，按从 nums[0] 到 nums[nums.length - 1] 标记；
- 只有当 nums[i] 和 nums[j] 共用一个大于 1 的公因数时，nums[i] 和 nums[j] 之间才有一条边。

返回 图中最大连通组件的大小 。

示例 1：
https://assets.leetcode.com/uploads/2018/12/01/ex1.png

输入：nums = [4,6,15,35]
输出：4

示例 2：
https://assets.leetcode.com/uploads/2018/12/01/ex2.png

输入：nums = [20,50,9,63]
输出：2

示例 3：
https://assets.leetcode.com/uploads/2018/12/01/ex3.png

输入：nums = [2,3,6,7,4,12,21,39]
输出：8

提示：
1 <= nums.length <= 2 * 10^4
1 <= nums[i] <= 10^5
nums 中所有值都 不同

https://leetcode.cn/problems/largest-component-size-by-common-factor/
"""

from dataclasses import InitVar, dataclass, field
from math import isqrt


@dataclass(slots=True)
class UnionFind:
    len: InitVar[int]
    _an: list[int] = field(init=False)
    _size: list[int] = field(init=False)

    def __post_init__(self, len: int):
        self._an = list(range(len))
        self._size = [1] * len

    def union(self, u: int, v: int):
        if (an_u := self.find(u)) == (an_v := self.find(v)):
            return
        smaller, bigger = (an_u, an_v) if self._size[an_u] < self._size[an_v] else (an_v, an_u)
        self._an[smaller] = bigger
        self._size[bigger] += self._size[smaller]

    def find(self, v: int):
        an = v
        while (parent := self._an[an]) != an:
            an = parent
        p = v
        while (parent := self._an[p]) != p:
            self._an[p] = an
            p = parent
        return an

    def max_size(self) -> int:
        return max(self._size)


class Solution:
    def largestComponentSize(self, nums: list[int]) -> int:
        spf = self._spf(nums)
        factor_roots: dict[int, int] = {}
        uf = UnionFind(len(nums))

        for i, num in enumerate(nums):
            factors = self._prime_factors(spf, num)
            for factor in factors:
                if (fi := factor_roots.setdefault(factor, i)) != i:
                    uf.union(i, fi)

        return uf.max_size()

    def _spf(self, nums: list[int]) -> list[int]:
        M = max(nums)
        spf = list(range(M + 1))

        for i in range(2, isqrt(M) + 1):
            if spf[i] != i:
                continue
            for n in range(i**2, M + 1, i):
                if spf[n] == n:
                    spf[n] = i
        return spf

    def _prime_factors(self, spf: list[int], num: int) -> list[int]:
        res = []
        while num > 1:
            factor = spf[num]
            while num > 1 and num % factor == 0:
                num //= factor
            res.append(factor)
        return res


if __name__ == "__main__":
    cases = [
        [4, 6, 15, 35],  # 4
        [20, 50, 9, 63],  # 2
        [2, 3, 6, 7, 4, 12, 21, 39],  # 8
    ]
    for nums in cases:
        print(Solution().largestComponentSize(nums))
