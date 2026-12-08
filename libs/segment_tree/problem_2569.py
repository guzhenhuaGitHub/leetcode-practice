"""
2569. 更新数组后处理求和查询

给你两个下标从 0 开始的数组 nums1 和 nums2 ，和一个二维数组 queries 表示一些操作。总共有 3 种类型的操作：

操作类型 1 为 queries[i] = [1, l, r] 。你需要将 nums1 从下标 l 到下标 r 的所有 0 反转成 1 并且所有 1 反转成 0 。l 和 r 下标都从 0 开始。

操作类型 2 为 queries[i] = [2, p, 0] 。对于 0 <= i < n 中的所有下标，令 nums2[i] = nums2[i] + nums1[i] * p 。

操作类型 3 为 queries[i] = [3, 0, 0] 。求 nums2 中所有元素的和。

请你返回一个 数组，包含 所有第三种操作类型 的答案。

示例 1：

输入：nums1 = [1,0,1], nums2 = [0,0,0], queries = [[1,1,1],[2,1,0],[3,0,0]]

输出：[3]

解释：第一个操作后 nums1 变为 [1,1,1] 。第二个操作后，nums2 变成 [1,1,1] ，所以第三个操作的答案为 3 。所以返回 [3] 。

示例 2：

输入：nums1 = [1], nums2 = [5], queries = [[2,0,0],[3,0,0]]

输出：[5]

解释：第一个操作后，nums2 保持不变为 [5] ，所以第二个操作的答案是 5 。所以返回 [5] 。

提示：

1 <= nums1.length,nums2.length <= 10^5

nums1.length = nums2.length

1 <= queries.length <= 10^5

queries[i].length = 3

0 <= l <= r <= nums1.length - 1

0 <= p <= 10^6

0 <= nums1[i] <= 1

0 <= nums2[i] <= 10^9

官方解题提示：

1. 使用懒标记线段树来快速处理查询。

https://leetcode.cn/problems/handling-sum-queries-after-update/
"""


class SegmentNode:
    __slots__ = ("start", "end", "ones", "flip", "left", "right")

    def __init__(self, nums: list[int], start: int, end: int) -> None:
        self.start, self.end = start, end
        self.flip = False
        self.left: SegmentNode | None = None
        self.right: SegmentNode | None = None

        if start == end:
            self.ones = nums[start]
        else:
            mid = (start + end) // 2
            self.left = SegmentNode(nums, start, mid)
            self.right = SegmentNode(nums, mid + 1, end)
            self.ones = self.left.ones + self.right.ones

    def apply_flip(self) -> None:
        self.ones = (self.end + 1 - self.start) - self.ones
        self.flip ^= True

    def pull_down(self) -> None:
        if not self.flip:
            return

        assert self.left and self.right
        self.left.apply_flip()
        self.right.apply_flip()
        self.flip = False


class SegmentTree:
    def __init__(self, nums: list[int]) -> None:
        self.root = SegmentNode(nums, 0, len(nums) - 1)

    def flip(self, start: int, end: int):
        self._flip(self.root, start, end)

    def _flip(self, node: SegmentNode | None, start: int, end: int):
        if not node or node.end < start or end < node.start:
            return

        if start <= node.start <= node.end <= end:
            node.apply_flip()
            return

        node.pull_down()
        assert node.left and node.right
        self._flip(node.left, start, end)
        self._flip(node.right, start, end)
        node.ones = node.left.ones + node.right.ones


class Solution:
    def handleQuery(
        self, nums1: list[int], nums2: list[int], queries: list[list[int]]
    ) -> list[int]:
        tree, total, res = SegmentTree(nums1), sum(nums2), []
        for query in queries:
            match query[0]:
                case 1:
                    tree.flip(query[1], query[2])
                case 2:
                    total += tree.root.ones * query[1]
                case 3:
                    res.append(total)
        return res


if __name__ == "__main__":
    case = (
        [0, 1, 1, 0, 1, 0, 0, 1, 0, 0, 0, 0, 1, 1, 0, 1, 1, 0, 1],
        [6, 10, 9, 14, 32, 15, 18, 26, 8, 25, 44, 8, 19, 47, 37, 19, 5, 28, 40],
        [
            [1, 12, 15],
            [1, 13, 18],
            [2, 15, 0],
            [1, 11, 15],
            [2, 3, 0],
            [1, 3, 11],
            [1, 17, 17],
            [3, 0, 0],
            [2, 30, 0],
            [2, 6, 0],
            [2, 14, 0],
            [1, 7, 14],
            [2, 30, 0],
            [3, 0, 0],
            [1, 11, 18],
            [3, 0, 0],
            [3, 0, 0],
        ],
    )
    print(Solution().handleQuery(case[0], case[1], case[2]))
