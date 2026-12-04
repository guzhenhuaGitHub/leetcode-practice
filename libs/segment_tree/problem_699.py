"""
699. 掉落的方块

在二维平面上的 x 轴上，放置着一些方块。

给你一个二维整数数组 positions ，其中 positions[i] = [lefti, sideLengthi] 表示：第 i 个方块边长为 sideLengthi ，其左侧边与 x 轴上坐标点 lefti 对齐。

每个方块都从一个比目前所有的落地方块更高的高度掉落而下。方块沿 y 轴负方向下落，直到着陆到另一个正方形的顶边或者是 x 轴上。一个方块仅仅是擦过另一个方块的左侧边或右侧边不算着陆。一旦着陆，它就会固定在原地，无法移动。

在每个方块掉落后，你必须记录目前所有已经落稳的方块堆叠的最高高度。

返回一个整数数组 ans ，其中 ans[i] 表示在第 i 块方块掉落后堆叠的最高高度。

示例 1：

示例图片：https://assets.leetcode.com/uploads/2021/04/28/fallingsq1-plane.jpg
输入：positions = [[1,2],[2,3],[6,1]]
输出：[2,5,5]
解释：
第 1 个方块掉落后，最高的堆叠由方块 1 组成，堆叠的最高高度为 2 。
第 2 个方块掉落后，最高的堆叠由方块 1 和 2 组成，堆叠的最高高度为 5 。
第 3 个方块掉落后，最高的堆叠仍然由方块 1 和 2 组成，堆叠的最高高度为 5 。
因此，返回 [2, 5, 5] 作为答案。

示例 2：

输入：positions = [[100,100],[200,100]]
输出：[100,100]
解释：
第 1 个方块掉落后，最高的堆叠由方块 1 组成，堆叠的最高高度为 100 。
第 2 个方块掉落后，最高的堆叠可以由方块 1 组成也可以由方块 2 组成，堆叠的最高高度为 100 。
因此，返回 [100, 100] 作为答案。
注意，方块 2 擦过方块 1 的右侧边，但不会算作在方块 1 上着陆。

提示：

- 1 <= positions.length <= 1000
- 1 <= lefti <= 10^8
- 1 <= sideLengthi <= 10^6

官方解题提示（接口提供英文，保留原文）：

1. If positions = [[10, 20], [20, 30]], this is the same as [[1, 2], [2, 3]].  Currently, the values of positions are very large.  Can you generalize this approach so as to make the values in positions manageable?

https://leetcode.cn/problems/falling-squares/
"""


class SegmentNode:
    def __init__(self, start: int, end: int) -> None:
        self.max_height = 0
        self.lazy: int | None = None
        self.start, self.end = start, end
        self.left: SegmentNode | None = None
        self.right: SegmentNode | None = None

    def apply(self, height: int):
        self.max_height = height
        self.lazy = height

    def push_down(self):
        if self.lazy is None or self.start == self.end:
            return

        if self.left:
            self.left.apply(self.lazy)

        if self.right:
            self.right.apply(self.lazy)

        self.lazy = None


class SegmentTree:
    def __init__(self, start: int, end: int) -> None:
        self.root = SegmentNode(start, end)

    def update(self, height: int, start: int, end: int) -> int:
        max_height = self._max_height(self.root, start, end)
        return self._update(self.root, max_height + height, start, end)

    def _update(
        self, node: SegmentNode, new_max_height: int, start: int, end: int
    ) -> int:
        if end < node.start or node.end < start:
            return node.max_height

        if start <= node.start <= node.end <= end:
            node.apply(new_max_height)
            return new_max_height

        self._grow_if_needed(node)
        node.push_down()

        assert node.left and node.right
        new_height = max(
            self._update(node.left, new_max_height, start, end),
            self._update(node.right, new_max_height, start, end),
        )
        node.max_height = new_height
        return new_height

    def _max_height(self, node: SegmentNode | None, start: int, end: int) -> int:
        if not node or end < node.start or node.end < start:
            return 0

        if node.lazy is not None:
            return node.lazy

        if start <= node.start <= node.end <= end:
            return node.max_height

        self._grow_if_needed(node)
        node.push_down()
        max_height = max(
            self._max_height(node.left, start, end),
            self._max_height(node.right, start, end),
        )

        return max_height

    def _grow_if_needed(self, node: SegmentNode):
        mid = (node.start + node.end) // 2

        if not node.left:
            node.left = SegmentNode(node.start, mid)

        if not node.right:
            node.right = SegmentNode(mid + 1, node.end)


class Solution:
    def fallingSquares(self, positions: list[list[int]]) -> list[int]:
        start = min(left for left, size in positions)
        end = max(left + size - 1 for left, size in positions)
        tree = SegmentTree(start, end)

        res = []
        for left, size in positions:
            height = tree.update(size, left, left + size - 1)
            res.append(height)

        return res


if __name__ == "__main__":
    # positions = [[1, 2], [2, 3], [6, 1]]
    # positions = [[1, 1], [2, 1], [2, 31], [1, 1], [1, 1], [1, 1]]
    positions = [[1, 1], [2, 1], [2, 31], [3, 1]]
    print(Solution().fallingSquares(positions))
