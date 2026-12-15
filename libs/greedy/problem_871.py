"""
871. 最低加油次数

汽车从起点出发驶向目的地，该目的地位于出发位置东面 target 英里处。

沿途有加油站，用数组 stations 表示。其中 stations[i] = [position_i, fuel_i] 表示第 i 个加油站位于出发位置东面 position_i 英里处，并且有 fuel_i 升汽油。

假设汽车油箱的容量是无限的，其中最初有 startFuel 升燃料。它每行驶 1 英里就会用掉 1 升汽油。当汽车到达加油站时，它可能停下来加油，将所有汽油从加油站转移到汽车中。

为了到达目的地，汽车所必要的最低加油次数是多少？如果无法到达目的地，则返回 -1 。

注意：如果汽车到达加油站时剩余燃料为 0，它仍然可以在那里加油。如果汽车到达目的地时剩余燃料为 0，仍然认为它已经到达目的地。

示例 1：

输入：target = 1, startFuel = 1, stations = []
输出：0
解释：可以在不加油的情况下到达目的地。

示例 2：

输入：target = 100, startFuel = 1, stations = [[10,100]]
输出：-1
解释：无法抵达目的地，甚至无法到达第一个加油站。

示例 3：

输入：target = 100, startFuel = 10, stations = [[10,60],[20,30],[30,30],[60,40]]
输出：2
解释：
出发时有 10 升燃料。
开车来到距起点 10 英里处的加油站，消耗 10 升燃料。将汽油从 0 升加到 60 升。
然后，从 10 英里处的加油站开到 60 英里处的加油站（消耗 50 升燃料），
并将汽油从 10 升加到 50 升。然后开车抵达目的地。
沿途在两个加油站停靠，所以返回 2 。

提示：

1 <= target, startFuel <= 10^9
0 <= stations.length <= 500
1 <= position_i < position_{i+1} < target
1 <= fuel_i < 10^9

https://leetcode.cn/problems/minimum-number-of-refueling-stops/
"""

from dataclasses import dataclass, field


@dataclass(slots=True)
class MaxHeap:
    _ary: list[int] = field(default_factory=list, init=False)

    def __len__(self) -> int:
        return len(self._ary)

    def top(self) -> int | None:
        return self._ary[0] if self._ary else None

    def add(self, num: int):
        self._ary.append(num)
        self._rise(len(self) - 1)

    def pop(self) -> int | None:
        if (top := self.top()) is not None:
            self._ary[0] = self._ary[-1]
            self._ary.pop()
            self._sink(0)
        return top

    def _rise(self, i: int):
        while i:
            parent = self._parent(i)
            if self._ary[i] <= self._ary[parent]:
                break
            self._ary[i], self._ary[parent] = self._ary[parent], self._ary[i]
            i = parent

    def _sink(self, i: int):
        while left := self._left(i):
            right = self._right(i)
            target = left if not right or self._ary[left] > self._ary[right] else right
            if self._ary[target] <= self._ary[i]:
                break
            self._ary[i], self._ary[target] = self._ary[target], self._ary[i]
            i = target

    def _parent(self, i: int) -> int:
        return (i - 1) // 2

    def _left(self, i: int) -> int | None:
        return left if (left := i * 2 + 1) < len(self) else None

    def _right(self, i: int) -> int | None:
        return right if (right := i * 2 + 2) < len(self) else None


class Solution:
    def minRefuelStops(
        self, target: int, startFuel: int, stations: list[list[int]]
    ) -> int:
        max_heap = MaxHeap()
        res, i, farthest = 0, 0, startFuel
        while farthest < target:
            while i < len(stations):
                position, fuel = stations[i]
                if position <= farthest:
                    max_heap.add(fuel)
                    i += 1
                else:
                    break

            if not (best := max_heap.pop()):
                return -1

            farthest += best
            res += 1

        return res


if __name__ == "__main__":
    cases = [
        (1, 1, []),  # 0
        (100, 1, [[10, 100]]),  # -1
        (100, 10, [[10, 60], [20, 30], [30, 30], [60, 40]]),  # 2
        (100, 25, [[10, 10], [20, 80]]),  # 1
    ]

    s = Solution()
    for case in cases:
        print(s.minRefuelStops(case[0], case[1], case[2]))
