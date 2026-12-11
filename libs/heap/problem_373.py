"""
373. 查找和最小的 K 对数字

给定两个以 非递减顺序排列 的整数数组 nums1 和 nums2，以及一个整数 k。

定义一对值 (u,v)，其中第一个元素来自 nums1，第二个元素来自 nums2。

请找到和最小的 k 个数对 (u1,v1), (u2,v2) ... (uk,vk)。

示例 1：

输入：nums1 = [1,7,11], nums2 = [2,4,6], k = 3
输出：[[1,2],[1,4],[1,6]]
解释：返回序列中的前 3 对数：
     [1,2],[1,4],[1,6],[7,2],[7,4],[11,2],[7,6],[11,4],[11,6]

示例 2：

输入：nums1 = [1,1,2], nums2 = [1,2,3], k = 2
输出：[[1,1],[1,1]]
解释：返回序列中的前 2 对数：
     [1,1],[1,1],[1,2],[2,1],[1,2],[2,2],[1,3],[1,3],[2,3]

提示：

1 <= nums1.length, nums2.length <= 10^5
-10^9 <= nums1[i], nums2[i] <= 10^9
nums1 和 nums2 均为 升序排列
1 <= k <= 10^4
k <= nums1.length * nums2.length

https://leetcode.cn/problems/find-k-pairs-with-smallest-sums/
"""

from dataclasses import dataclass, field


@dataclass(slots=True)
class MinHeap:
    type Element = tuple[int, int, int]
    _ary: list[Element] = field(default_factory=list, init=False)

    def top(self) -> Element | None:
        return self._ary[0] if self._ary else None

    def pop(self) -> Element | None:
        _min = self.top()
        if _min is not None:
            self._ary[0] = self._ary[-1]
            self._ary.pop()
            self._sink(0)
        return _min

    def add(self, e: Element):
        self._ary.append(e)
        self._raise(len(self._ary) - 1)

    def _compare(self, e1: Element, e2: Element) -> int:
        return e1[0] - e2[0]

    def _raise(self, i: int) -> int:
        while i:
            parent = self._parent(i)
            if self._compare(self._ary[parent], self._ary[i]) <= 0:
                break
            self._ary[i], self._ary[parent] = self._ary[parent], self._ary[i]
            i = parent
        return i

    def _sink(self, i: int) -> int:
        while left := self._left(i):
            right = self._right(i)
            target = (
                left if right is None or self._ary[left] < self._ary[right] else right
            )
            if self._compare(self._ary[i], self._ary[target]) <= 0:
                break
            self._ary[i], self._ary[target] = self._ary[target], self._ary[i]
            i = target
        return i

    def _parent(self, i: int) -> int:
        return (i - 1) // 2

    def _left(self, i: int) -> int | None:
        return left if (left := i * 2 + 1) < len(self._ary) else None

    def _right(self, i: int) -> int | None:
        return right if (right := i * 2 + 2) < len(self._ary) else None


class Solution:
    def kSmallestPairs(
        self, nums1: list[int], nums2: list[int], k: int
    ) -> list[list[int]]:
        heap = MinHeap()
        for sum, u, v in (
            (nums1[u] + nums2[0], u, 0) for u in range(min(k, len(nums1)))
        ):
            heap.add((sum, u, v))

        res: list[list[int]] = []
        while len(res) < k and (t := heap.pop()) is not None:
            u, v = t[1], t[2]
            if v + 1 < len(nums2):
                heap.add((nums1[u] + nums2[v + 1], u, v + 1))
            res.append([nums1[u], nums2[v]])
        return res


if __name__ == "__main__":
    s = Solution()
    print(
        s.kSmallestPairs(nums1=[1, 7, 11], nums2=[2, 4, 6], k=3)
    )  # [[1,2],[1,4],[1,6]]
    print(s.kSmallestPairs(nums1=[1, 1, 2], nums2=[1, 2, 3], k=2))  # [[1,1],[1,1]]
