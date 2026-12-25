"""
765. 情侣牵手
难度：困难

n 对情侣坐在连续排列的 2n 个座位上，想要牵到对方的手。

人和座位由一个整数数组 row 表示，其中 row[i] 是坐在第 i 个座位上的人的 ID。情侣们按顺序编号，第一对是 (0, 1)，第二对是 (2, 3)，以此类推，最后一对是 (2n - 2, 2n - 1)。

返回 最少交换座位的次数，以便每对情侣可以并肩坐在一起。 每次交换可选择任意两人，让他们站起来交换座位。

示例 1:
输入: row = [0,2,1,3]
输出: 1
解释: 只需要交换第二个人（row[1]）和第三个人（row[2]）的位置即可。

示例 2:
输入: row = [3,2,0,1]
输出: 0
解释: 无需交换座位，所有的情侣都已经可以手牵手了。

提示:
2n == row.length
2 <= n <= 30
n 是偶数
0 <= row[i] < 2n
row 中所有元素均无重复

解题提示：
1. 假设共有 N 张双人沙发。对于每对情侣，在他们各自所坐的沙发之间连一条边。

https://leetcode.cn/problems/couples-holding-hands/
"""

from dataclasses import InitVar, dataclass, field


@dataclass(slots=True)
class UnionFind:
    _len: InitVar[int]
    _an: list[int] = field(init=False)

    def __post_init__(self, _len: int):
        self._an = list(range(_len))

    def union(self, a: int, b: int) -> bool:
        if (pa := self.find(a)) == (pb := self.find(b)):
            return False
        self._an[pa] = pb
        return True

    def find(self, a: int) -> int:
        an = p = a
        while (next := self._an[an]) != an:
            an = next
        while (next := self._an[p]) != p:
            self._an[p] = an
            p = next
        return an


class Solution:
    def minSwapsCouples(self, row: list[int]) -> int:
        uf = UnionFind(len(row) // 2)
        res = 0
        for i in range(0, len(row), 2):
            a, b = row[i] // 2, row[i + 1] // 2
            if uf.union(a, b):
                res += 1
        return res


if __name__ == "__main__":
    cases = [
        [0, 2, 1, 3],  # 1
        [3, 2, 0, 1],  # 0
    ]
    for row in cases:
        print(Solution().minSwapsCouples(row))
