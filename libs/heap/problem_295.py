"""
295. 数据流的中位数

中位数是有序整数列表中的中间值。如果列表的大小是偶数，则没有中间值，
中位数是两个中间值的平均值。

例如 arr = [2,3,4] 的中位数是 3。
例如 arr = [2,3] 的中位数是 (2 + 3) / 2 = 2.5。

实现 MedianFinder 类:

MedianFinder() 初始化 MedianFinder 对象。
void addNum(int num) 将数据流中的整数 num 添加到数据结构中。
double findMedian() 返回到目前为止所有元素的中位数。
与实际答案相差 10^-5 以内的答案将被接受。

示例 1：

输入
["MedianFinder", "addNum", "addNum", "findMedian", "addNum", "findMedian"]
[[], [1], [2], [], [3], []]
输出
[null, null, null, 1.5, null, 2.0]

解释
MedianFinder medianFinder = new MedianFinder();
medianFinder.addNum(1);    // arr = [1]
medianFinder.addNum(2);    // arr = [1, 2]
medianFinder.findMedian(); // 返回 1.5 ((1 + 2) / 2)
medianFinder.addNum(3);    // arr[1, 2, 3]
medianFinder.findMedian(); // return 2.0

提示:

-10^5 <= num <= 10^5
在调用 findMedian 之前，数据结构中至少有一个元素
最多 5 * 10^4 次调用 addNum 和 findMedian

https://leetcode.cn/problems/find-median-from-data-stream/
"""

from dataclasses import dataclass, field


@dataclass(slots=True)
class MinHeap:
    _ary: list[int] = field(default_factory=list, init=False)

    def __len__(self) -> int:
        return len(self._ary)

    def top(self) -> int | None:
        return self._ary[0] if self._ary else None

    def add(self, val: int):
        self._ary.append(val)
        self._raise(len(self._ary) - 1)

    def pop(self) -> int | None:
        top = self.top()
        if top is not None:
            self._ary[0] = self._ary[-1]
            self._ary.pop()
            self._sink(0)
        return top

    def _sink(self, i: int):
        while left := self._left(i):
            right = self._right(i)
            target = (
                left if right is None or self._ary[left] < self._ary[right] else right
            )
            if self._ary[i] <= self._ary[target]:
                break
            self._ary[i], self._ary[target] = self._ary[target], self._ary[i]
            i = target
        return i

    def _raise(self, i: int):
        while i:
            parent = self._parent(i)
            if self._ary[parent] <= self._ary[i]:
                break
            self._ary[i], self._ary[parent] = self._ary[parent], self._ary[i]
            i = parent
        return i

    def _parent(self, i: int):
        return (i - 1) // 2

    def _left(self, i: int) -> int | None:
        return left if (left := i * 2 + 1) < len(self._ary) else None

    def _right(self, i: int) -> int | None:
        return right if (right := i * 2 + 2) < len(self._ary) else None

    def _depth(self, i: int) -> int:
        return (i + 1).bit_length() - 1


@dataclass(slots=True)
class MedianFinder:
    min_heap: MinHeap = field(default_factory=MinHeap, init=False)
    max_heap: MinHeap = field(default_factory=MinHeap, init=False)

    def addNum(self, num: int) -> None:
        self.max_heap.add(-num)
        if (top := self.max_heap.pop()) is not None:
            self.min_heap.add(-top)
        while len(self.max_heap) < len(self.min_heap):
            if (top := self.min_heap.pop()) is not None:
                self.max_heap.add(-top)

    def findMedian(self) -> float:
        min_top, max_top = self.min_heap.top() or 0, -(self.max_heap.top() or 0)
        return (
            (min_top + max_top) / 2
            if len(self.min_heap) == len(self.max_heap)
            else max_top
        )


# Your MedianFinder object will be instantiated and called as such:
# obj = MedianFinder()
# obj.addNum(num)
# param_2 = obj.findMedian()

if __name__ == "__main__":
    cases = [
        # ([1, 2, 3], [1, 2]),  # [1.5, 2]
        ([3, 2, 1, 0, -1], [0, 1, 2, 3, 4]),  # [3, 2.5, 2, 1.5, 1]
    ]
    for nums, finds in cases:
        finder = MedianFinder()
        s = set(finds)
        res = []
        for i, num in enumerate(nums):
            finder.addNum(num)
            if i in s:
                res.append(finder.findMedian())
        print(res)
