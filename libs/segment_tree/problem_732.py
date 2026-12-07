"""
732. 我的日程安排表 III

当 k 个日程存在一些非空交集时（即, k 个日程包含了一些相同时间），就会产生 k 次预订。

给你一些日程安排 [startTime, endTime) ，请你在每个日程安排添加后，返回一个整数 k ，表示所有先前日程安排会产生的最大 k 次预订。

实现一个 MyCalendarThree 类来存放你的日程安排，你可以一直添加新的日程安排。

- MyCalendarThree() 初始化对象。
- int book(int startTime, int endTime) 返回一个整数 k ，表示日历中存在的 k 次预订的最大值。

示例：

输入：
["MyCalendarThree", "book", "book", "book", "book", "book", "book"]
[[], [10, 20], [50, 60], [10, 40], [5, 15], [5, 10], [25, 55]]
输出：
[null, 1, 1, 2, 3, 3, 3]

解释：
MyCalendarThree myCalendarThree = new MyCalendarThree();
myCalendarThree.book(10, 20); // 返回 1 ，第一个日程安排可以预订并且不存在相交，所以最大 k 次预订是 1 次预订。
myCalendarThree.book(50, 60); // 返回 1 ，第二个日程安排可以预订并且不存在相交，所以最大 k 次预订是 1 次预订。
myCalendarThree.book(10, 40); // 返回 2 ，第三个日程安排 [10, 40) 与第一个日程安排相交，所以最大 k 次预订是 2 次预订。
myCalendarThree.book(5, 15); // 返回 3 ，剩下的日程安排的最大 k 次预订是 3 次预订。
myCalendarThree.book(5, 10); // 返回 3
myCalendarThree.book(25, 55); // 返回 3

提示：

- 0 <= startTime < endTime <= 10^9
- 每个测试用例，调用 book 函数最多不超过 400 次

官方解题提示：

1. 将每个区间 [start, end) 视为两个事件："start" 和 "end"，并按排序顺序处理。

https://leetcode.cn/problems/my-calendar-iii/
"""


class SegmentNode:
    def __init__(self, start: int, end: int) -> None:
        self.start, self.end = start, end
        self.k = self._lazy = 0
        self.left: SegmentNode | None = None
        self.right: SegmentNode | None = None

    def has_intersection(self, start: int, end: int):
        return max(self.start, start) < min(self.end, end)


class SegmentTree:
    def __init__(self) -> None:
        self.root = SegmentNode(0, 10**9)

    def add(self, start: int, end: int):
        self._add(self.root, start, end)

    def _add(self, node: SegmentNode, start: int, end: int):
        if not node.has_intersection(start, end):
            return

        self._grow_if_needed(node, start, end)

        if start <= node.start < node.end <= end:
            node.k += 1
            node._lazy += 1
            return

        assert node.left and node.right
        self._add(node.left, start, end)
        self._add(node.right, start, end)
        node.k = node._lazy + max(node.left.k, node.right.k)

    def _grow_if_needed(self, node: SegmentNode, start: int, end: int):
        if not node.has_intersection(start, end):
            return

        mid = (node.start + node.end) // 2
        if not node.left:
            node.left = SegmentNode(node.start, mid)
        if not node.right:
            node.right = SegmentNode(mid, node.end)


class MyCalendarThree:
    def __init__(self) -> None:
        self.segment_tree = SegmentTree()

    def book(self, startTime: int, endTime: int) -> int:
        self.segment_tree.add(startTime, endTime)
        return self.segment_tree.root.k


# Your MyCalendarThree object will be instantiated and called as such:
# obj = MyCalendarThree()
# param_1 = obj.book(startTime,endTime)

if __name__ == "__main__":
    schedule = [(10, 20), (50, 60), (10, 40), (5, 15), (5, 10), (25, 55)]

    obj = MyCalendarThree()
    print(list(obj.book(start, end) for start, end in schedule))
