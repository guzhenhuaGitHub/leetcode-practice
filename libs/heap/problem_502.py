"""
502. IPO

假设 力扣（LeetCode）即将开始 IPO。为了以更高的价格将股票卖给风险投资公司，
力扣 希望在 IPO 之前开展一些项目以增加其资本。由于资源有限，它只能在 IPO
之前完成最多 k 个不同的项目。帮助 力扣 设计完成最多 k 个不同项目后得到
最大总资本的方式。

给你 n 个项目。对于每个项目 i，它都有一个纯利润 profits[i]，
和启动该项目需要的最小资本 capital[i]。

最初，你的资本为 w。当你完成一个项目时，你将获得纯利润，
且利润将被添加到你的总资本中。

总而言之，从给定项目中选择最多 k 个不同项目的列表，以最大化最终资本，
并输出最终可获得的最多资本。

答案保证在 32 位有符号整数范围内。

示例 1：

输入：k = 2, w = 0, profits = [1,2,3], capital = [0,1,1]
输出：4
解释：
由于你的初始资本为 0，你仅可以从 0 号项目开始。
在完成后，你将获得 1 的利润，你的总资本将变为 1。
此时你可以选择开始 1 号或 2 号项目。
由于你最多可以选择两个项目，所以你需要完成 2 号项目以获得最大的资本。
因此，输出最后最大化的资本，为 0 + 1 + 3 = 4。

示例 2：

输入：k = 3, w = 0, profits = [1,2,3], capital = [0,1,2]
输出：6

提示：

1 <= k <= 10^5
0 <= w <= 10^9
n == profits.length
n == capital.length
1 <= n <= 10^5
0 <= profits[i] <= 10^4
0 <= capital[i] <= 10^9

https://leetcode.cn/problems/ipo/
"""

from dataclasses import dataclass, field


@dataclass(slots=True)
class MaxHeap:
    type Element = int
    _ary: list[Element] = field(default_factory=list, init=False)

    def __len__(self) -> int:
        return len(self._ary)

    def __str__(self) -> str:
        return str(self._ary)

    def top(self) -> Element | None:
        return self._ary[0] if self._ary else None

    def add(self, val: Element):
        self._ary.append(val)
        self._raise(len(self) - 1)

    def pop(self) -> Element | None:
        top = self.top()
        if top is not None:
            self._ary[0] = self._ary[len(self) - 1]
            self._ary.pop()
            self._sink(0)
        return top

    def _raise(self, i: int):
        while i:
            parent = self._parent(i)
            if self._compare(self._ary[i], self._ary[parent]) <= 0:
                break
            self._ary[i], self._ary[parent] = self._ary[parent], self._ary[i]
            i = parent
        return i

    def _sink(self, i: int):
        while left := self._left(i):
            right = self._right(i)
            target = (
                left
                if right is None or self._compare(self._ary[left], self._ary[right]) > 0
                else right
            )
            if self._compare(self._ary[i], self._ary[target]) >= 0:
                break
            self._ary[i], self._ary[target] = self._ary[target], self._ary[i]
            i = target
        return i

    def _compare(self, e1: Element, e2: Element) -> int:
        return e1 - e2

    def _parent(self, i: int) -> int:
        return (i - 1) // 2

    def _left(self, i: int) -> int | None:
        return left if (left := i * 2 + 1) < len(self) else None

    def _right(self, i: int) -> int | None:
        return right if (right := i * 2 + 2) < len(self) else None


class Solution:
    def findMaximizedCapital(
        self, k: int, w: int, profits: list[int], capital: list[int]
    ) -> int:
        projects = sorted(zip(profits, capital, strict=True), key=lambda a: a[1])
        heap = MaxHeap()
        cnt, ci, value = 0, 0, w
        while cnt < k:
            while ci < len(projects) and (p := projects[ci])[1] <= value:
                heap.add(p[0])
                ci += 1
            if not heap:
                break
            if poped := heap.pop():
                value += poped
                cnt += 1
        return value


if __name__ == "__main__":
    s = Solution()
    # print(s.findMaximizedCapital(k=2, w=0, profits=[1, 2, 3], capital=[0, 1, 1]))  # 4
    # print(s.findMaximizedCapital(k=3, w=0, profits=[1, 2, 3], capital=[0, 1, 2]))  # 6
    # print(s.findMaximizedCapital(100000, 0, [1], [0]))  # 1
    # print(s.findMaximizedCapital(1, 1_000_000_000, [10000], [1_000_000_000]))  # 10000
    # print(s.findMaximizedCapital(1, 0, [0], [0]))  # 0
    # print(s.findMaximizedCapital(1, 0, [0] * 10**5, [0] * 10**5))  # 0
    print(
        s.findMaximizedCapital(10**5, 10**9, [10**4] * 10**5, [10**9] * 10**5)
    )  # 2000000000
