"""
630. 课程表 III

这里有 n 门不同的在线课程，按从 1 到 n 编号。给你一个数组 courses ，其中 courses[i] = [durationi, lastDayi] 表示第 i 门课将会 持续 上 durationi 天课，并且必须在不晚于 lastDayi 的时候完成。

你的学期从第 1 天开始。且不能同时修读两门及两门以上的课程。

返回你最多可以修读的课程数目。

示例 1：

输入：courses = [[100, 200], [200, 1300], [1000, 1250], [2000, 3200]]
输出：3
解释：
这里一共有 4 门课程，但是你最多可以修 3 门：
首先，修第 1 门课，耗费 100 天，在第 100 天完成，在第 101 天开始下门课。
第二，修第 3 门课，耗费 1000 天，在第 1100 天完成，在第 1101 天开始下门课程。
第三，修第 2 门课，耗时 200 天，在第 1300 天完成。
第 4 门课现在不能修，因为将会在第 3300 天完成它，这已经超出了关闭日期。

示例 2：

输入：courses = [[1,2]]
输出：1

示例 3：

输入：courses = [[3,2],[4,3]]
输出：0

提示:

1 <= courses.length <= 10^4
1 <= durationi, lastDayi <= 10^4

https://leetcode.cn/problems/course-schedule-iii/
"""

from dataclasses import dataclass, field


@dataclass(slots=True)
class MaxHeap:
    _ary: list[int] = field(default_factory=list, init=False)

    def __len__(self) -> int:
        return len(self._ary)

    def top(self) -> int | None:
        return self._ary[0] if self._ary else None

    def add(self, val: int):
        self._ary.append(val)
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
            if self._ary[i] >= self._ary[target]:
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
    def scheduleCourse(self, courses: list[list[int]]) -> int:
        last_days: list[int] = sorted(set(last_day for duration, last_day in courses))
        buckets: dict[int, list[int]] = {}
        for duration, last_day in courses:
            if not buckets.get(last_day):
                buckets[last_day] = []
            buckets[last_day].append(duration)

        max_heap = MaxHeap()
        used = 0
        for last_day in last_days:
            if used < last_day:
                for duration in buckets[last_day]:
                    max_heap.add(duration)
                    used += duration
            while used > last_day and (longest := max_heap.pop()) is not None:
                used -= longest

        return len(max_heap)


if __name__ == "__main__":
    cases = [
        [[100, 200], [200, 1300], [1000, 1250], [2000, 3200]],  # 3
        [[1, 2]],  # 1
        [[3, 2], [4, 3]],  # 0
        [[3, 3], [2, 3], [1, 3]],  # 2
        [[800, 900], [200, 1000], [300, 1000], [400, 1000]],  # 3
    ]
    for courses in cases:
        print(Solution().scheduleCourse(courses))
