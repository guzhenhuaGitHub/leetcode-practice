"""
307. 区域和检索 - 数组可修改

给你一个数组 nums ，请你完成两类查询。

1. 其中一类查询要求更新数组 nums 下标对应的值
2. 另一类查询要求返回数组 nums 中索引 left 和索引 right 之间（包含）的nums元素的和，其中 left <= right

实现 NumArray 类：

- NumArray(int[] nums) 用整数数组 nums 初始化对象
- void update(int index, int val) 将 nums[index] 的值更新为 val
- int sumRange(int left, int right) 返回数组 nums 中索引 left 和索引 right 之间（包含）的nums元素的和（即，nums[left] + nums[left + 1], ..., nums[right]）

示例 1：

输入：
["NumArray", "sumRange", "update", "sumRange"]
[[[1, 3, 5]], [0, 2], [1, 2], [0, 2]]
输出：
[null, 9, null, 8]

解释：
NumArray numArray = new NumArray([1, 3, 5]);
numArray.sumRange(0, 2); // 返回 1 + 3 + 5 = 9
numArray.update(1, 2);   // nums = [1,2,5]
numArray.sumRange(0, 2); // 返回 1 + 2 + 5 = 8

提示：

- 1 <= nums.length <= 3 * 10^4
- -100 <= nums[i] <= 100
- 0 <= index < nums.length
- -100 <= val <= 100
- 0 <= left <= right < nums.length
- 调用 update 和 sumRange 方法次数不大于 3 * 10^4

https://leetcode.cn/problems/range-sum-query-mutable/
"""


class SegmentNode:
    def __init__(self, sum: int, start: int, end: int) -> None:
        self.sum = sum
        self.start = start
        self.end = end
        self.left: SegmentNode | None = None
        self.right: SegmentNode | None = None


class SegmentTree:
    def __init__(self, ary: list[int]) -> None:
        self.root = self._build(ary, 0, len(ary) - 1)

    def __str__(self) -> str:
        import json

        return json.dumps(
            self.root,
            default=lambda node: {
                "sum": node.sum,
                "range": f"[{node.start}, {node.end}]",
                "left": node.left,
                "right": node.right,
            },
            indent=2,
        )

    def _build(self, ary: list[int], start: int, end: int) -> SegmentNode:
        if start == end:
            return SegmentNode(ary[start], start, end)

        mid = (start + end) // 2
        left = self._build(ary, start, mid)
        right = self._build(ary, mid + 1, end)

        node = SegmentNode(left.sum + right.sum, start, end)
        node.left, node.right = left, right
        return node

    def update(self, index: int, val: int) -> None:
        self._update(self.root, index, val)

    def _update(self, node: SegmentNode | None, index: int, val: int) -> None:
        if not node or not (node.start <= index <= node.end):
            return

        if node.start == node.end:
            node.sum = val
            return

        self._update(node.left, index, val)
        self._update(node.right, index, val)
        node.sum = (node.left.sum if node.left else 0) + (
            node.right.sum if node.right else 0
        )

    def sum(self, left: int, right: int) -> int:
        return self._sum(self.root, left, right)

    def _sum(self, node: SegmentNode, left: int, right: int) -> int:
        if not node or right < node.start or node.end < left:
            return 0
        if left <= node.start and node.end <= right:
            return node.sum

        sum = 0
        if node.left:
            sum += self._sum(node.left, left, right)
        if node.right:
            sum += self._sum(node.right, left, right)
        return sum


class NumArray:
    def __init__(self, nums: list[int]):
        self.tree = SegmentTree(nums)

    def update(self, index: int, val: int) -> None:
        self.tree.update(index, val)

    def sumRange(self, left: int, right: int) -> int:
        return self.tree.sum(left, right)


# Your NumArray object will be instantiated and called as such:
# obj = NumArray(nums)
# obj.update(index,val)
# param_2 = obj.sumRange(left,right)

if __name__ == "__main__":
    obj = NumArray([100])
    obj.update(0, -100)
    param_2 = obj.sumRange(0, 0)
    print(param_2)
