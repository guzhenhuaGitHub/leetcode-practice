"""
1046. 最后一块石头的重量

有一堆石头，每块石头的重量都是正整数。

每一回合，从中选出两块最重的石头，然后将它们一起粉碎。
假设石头的重量分别为 x 和 y，且 x <= y。那么粉碎的可能结果如下：

- 如果 x == y，那么两块石头都会被完全粉碎；
- 如果 x != y，那么重量为 x 的石头将会完全粉碎，
  而重量为 y 的石头新重量为 y-x。

最后，最多只会剩下一块石头。返回此石头的重量。
如果没有石头剩下，就返回 0。

示例：

输入：[2,7,4,1,8,1]
输出：1
解释：
先选出 7 和 8，得到 1，所以数组转换为 [2,4,1,1,1]，
再选出 2 和 4，得到 2，所以数组转换为 [2,1,1,1]，
接着是 2 和 1，得到 1，所以数组转换为 [1,1,1]，
最后选出 1 和 1，得到 0，最终数组转换为 [1]，这就是最后剩下那块石头的重量。

提示：

1 <= stones.length <= 30
1 <= stones[i] <= 1000

解题提示：

1. 模拟整个过程。可以使用堆，或者在每次操作时对石子列表进行排序。

https://leetcode.cn/problems/last-stone-weight/
"""

from dataclasses import InitVar, dataclass, field


@dataclass(slots=True)
class Heap:
    ary: InitVar[list[int]]
    _ary: list[int] = field(default_factory=list, init=False)

    def __post_init__(self, ary: list[int]) -> None:
        for num in ary:
            self.add(num)

    def __len__(self):
        return len(self._ary)

    def top(self) -> int | None:
        return self._ary[0] if self._ary else None

    def add(self, val: int):
        self._ary.append(val)
        self._raise(len(self._ary) - 1)

    def pop(self, k: int) -> list[int]:
        top: list[int] = []
        for _ in range(min(k, len(self._ary))):
            top.append(self._ary[0])
            self._ary[0] = self._ary[-1]
            self._ary.pop()
            self._sink(0)
        return top

    def _raise(self, i: int):
        while i:
            parent = (i - 1) // 2
            if self._ary[i] > self._ary[parent]:
                self._ary[i], self._ary[parent] = self._ary[parent], self._ary[i]
            i = parent

    def _sink(self, i: int):
        while left := self._left_child_index(i):
            right = self._right_child_index(i)
            target_i = (
                left if not right or self._ary[left] > self._ary[right] else right
            )
            if self._ary[i] < self._ary[target_i]:
                self._ary[i], self._ary[target_i] = self._ary[target_i], self._ary[i]
                i = target_i
            else:
                break

    def _left_child_index(self, i: int) -> int | None:
        index = i * 2 + 1
        return index if index < len(self._ary) else None

    def _right_child_index(self, i: int) -> int | None:
        index = i * 2 + 2
        return index if index < len(self._ary) else None


class Solution:
    def lastStoneWeight(self, stones: list[int]) -> int:
        heap = Heap(stones)
        while len(heap) > 1:
            tops = heap.pop(2)
            if val := abs(tops[0] - tops[1]):
                heap.add(val)
        return heap.top() or 0


if __name__ == "__main__":
    s = Solution()
    print(s.lastStoneWeight([2, 7, 4, 1, 8, 1]))  # 1
