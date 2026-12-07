"""
715. Range 模块

Range模块是跟踪数字范围的模块。设计一个数据结构来跟踪表示为 半开区间 的范围并查询它们。

半开区间 [left, right) 表示所有 left <= x < right 的实数 x 。

实现 RangeModule 类:

- RangeModule() 初始化数据结构的对象。
- void addRange(int left, int right) 添加 半开区间 [left, right)，跟踪该区间中的每个实数。添加与当前跟踪的数字部分重叠的区间时，应当添加在区间 [left, right) 中尚未跟踪的任何数字到该区间中。
- boolean queryRange(int left, int right) 只有在当前正在跟踪区间 [left, right) 中的每一个实数时，才返回 true ，否则返回 false 。
- void removeRange(int left, int right) 停止跟踪 半开区间 [left, right) 中当前正在跟踪的每个实数。

示例 1：

输入
["RangeModule", "addRange", "removeRange", "queryRange", "queryRange", "queryRange"]
[[], [10, 20], [14, 16], [10, 14], [13, 15], [16, 17]]
输出
[null, null, null, true, false, true]

解释
RangeModule rangeModule = new RangeModule();
rangeModule.addRange(10, 20);
rangeModule.removeRange(14, 16);
rangeModule.queryRange(10, 14); 返回 true （区间 [10, 14) 中的每个数都正在被跟踪）
rangeModule.queryRange(13, 15); 返回 false（未跟踪区间 [13, 15) 中像 14, 14.03, 14.17 这样的数字）
rangeModule.queryRange(16, 17); 返回 true （尽管执行了删除操作，区间 [16, 17) 中的数字 16 仍然会被跟踪）

提示：

- 1 <= left < right <= 10^9
- 在单个测试用例中，对 addRange 、 queryRange 和 removeRange 的调用总数不超过 10^4 次

官方解题提示：

1. 维护一个由不相交区间组成的有序集合。addRange 和 removeRange 的时间复杂度与该集合的大小成线性关系；queryRange 的时间复杂度与该集合的大小成对数关系。

https://leetcode.cn/problems/range-module/
"""


class SegmentNode:
    def __init__(self, start: int, end: int) -> None:
        self.is_tracking = False
        self.lazy_tracking: bool | None = None
        self.start, self.end = start, end
        self.left: SegmentNode | None = None
        self.right: SegmentNode | None = None

    def __str__(self) -> str:
        if self.is_tracking:
            return f"[{self.start}, {self.end})"
        return f"{self.left or ''}{self.right or ''}"

    def has_intersection(self, start: int, end: int) -> bool:
        return max(self.start, start) < min(self.end, end)

    def apply_tracking(self, tracking: bool):
        self.is_tracking = tracking
        self.lazy_tracking = tracking

    def push_down(self):
        if self.lazy_tracking is None or self.start + 1 == self.end:
            return

        assert self.left and self.right
        self.left.apply_tracking(self.lazy_tracking)
        self.right.apply_tracking(self.lazy_tracking)
        self.lazy_tracking = None


class SegmentTree:
    def __init__(self) -> None:
        self.root = SegmentNode(0, 10**9)

    def __str__(self) -> str:
        return f"{self.root}"

    def add_range(self, start: int, end: int):
        self._set_range(self.root, True, start, end)

    def remove_range(self, start: int, end: int):
        self._set_range(self.root, False, start, end)

    def search_range(self, start: int, end: int) -> bool:
        return self._search_range(self.root, start, end)

    def _set_range(self, node: SegmentNode, tracking: bool, start: int, end: int):
        if end <= node.start or node.end <= start:
            return

        if start <= node.start < node.end <= end:
            return node.apply_tracking(tracking)

        self._grow_if_needed(node)
        node.push_down()

        assert node.left and node.right
        self._set_range(node.left, tracking, start, end)
        self._set_range(node.right, tracking, start, end)
        node.is_tracking = node.left.is_tracking and node.right.is_tracking

    def _search_range(self, node: SegmentNode, start: int, end: int) -> bool:
        if start <= node.start < node.end <= end:
            return node.is_tracking

        self._grow_if_needed(node)
        node.push_down()

        assert node.left and node.right
        res: set[bool] = set()
        if node.left.has_intersection(start, end):
            res.add(self._search_range(node.left, start, end))
        if node.right.has_intersection(start, end):
            res.add(self._search_range(node.right, start, end))
        return all(res)

    def _grow_if_needed(self, node: SegmentNode):
        if node.start + 1 == node.end:
            return

        mid = (node.start + node.end) // 2
        if not node.left:
            node.left = SegmentNode(node.start, mid)
        if not node.right:
            node.right = SegmentNode(mid, node.end)


class RangeModule:
    def __init__(self) -> None:
        self.segment_tree = SegmentTree()

    def addRange(self, left: int, right: int) -> None:
        self.segment_tree.add_range(left, right)

    def queryRange(self, left: int, right: int) -> bool:
        return self.segment_tree.search_range(left, right)

    def removeRange(self, left: int, right: int) -> None:
        self.segment_tree.remove_range(left, right)


# Your RangeModule object will be instantiated and called as such:
# obj = RangeModule()
# obj.addRange(left,right)
# param_2 = obj.queryRange(left,right)
# obj.removeRange(left,right)

if __name__ == "__main__":
    operations = [
        ("addRange", 1, 6),
        ("removeRange", 1, 4),
        ("addRange", 1, 3),
        ("queryRange", 1, 6),
    ]

    obj = RangeModule()
    for op, left, right in operations:
        match op:
            case "addRange":
                obj.addRange(left, right)
                print(obj.segment_tree)
            case "removeRange":
                obj.removeRange(left, right)
                print(obj.segment_tree)
            case "queryRange":
                print(obj.queryRange(left, right))
