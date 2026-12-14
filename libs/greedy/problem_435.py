"""
435. 无重叠区间

给定一个区间的集合 intervals，其中 intervals[i] = [start_i, end_i]。
返回需要移除区间的最小数量，使剩余区间互不重叠。

注意只在一点上接触的区间是不重叠的。例如 [1, 2] 和 [2, 3] 是不重叠的。

示例 1:

输入: intervals = [[1,2],[2,3],[3,4],[1,3]]
输出: 1
解释: 移除 [1,3] 后，剩下的区间没有重叠。

示例 2:

输入: intervals = [ [1,2], [1,2], [1,2] ]
输出: 2
解释: 你需要移除两个 [1,2] 来使剩下的区间没有重叠。

示例 3:

输入: intervals = [ [1,2], [2,3] ]
输出: 0
解释: 你不需要移除任何区间，因为它们已经是无重叠的了。

提示:

1 <= intervals.length <= 10^5
intervals[i].length == 2
-5 * 10^4 <= start_i < end_i <= 5 * 10^4

https://leetcode.cn/problems/non-overlapping-intervals/
"""


class Solution:
    def eraseOverlapIntervals(self, intervals: list[list[int]]) -> int:
        sorted_intervals = sorted(intervals)
        curr = sorted_intervals[0]
        res = 0
        for i in range(1, len(sorted_intervals)):
            interval = sorted_intervals[i]
            if curr[1] <= interval[0]:
                curr = interval
            else:
                if curr[1] > interval[1]:
                    curr = interval
                res += 1
        return res


if __name__ == "__main__":
    cases = [
        # [[1, 2], [2, 3], [3, 4], [1, 3]],  # 1
        # [[1, 2], [1, 2], [1, 2]],  # 2
        # [[1, 2], [2, 3]],  # 0
        # [[1, 3], [4, 6], [2, 5]],  # 1
        # [[1, 4], [1, 5], [1, 3]],  # 2
        # [[0, 10], [1, 2], [2, 3], [3, 4]],  # 1
        [[2, 4], [0, 2], [1, 3]],  # 1
    ]

    s = Solution()
    for case in cases:
        print(s.eraseOverlapIntervals(case))
