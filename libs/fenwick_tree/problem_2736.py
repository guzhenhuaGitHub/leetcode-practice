"""
2736. 最大和查询
难度：困难

给你两个长度为 n 、下标从 0 开始的整数数组 nums1 和 nums2 ，另给你一个下标从 1 开始的二维数组 queries ，其中 queries[i] = [x_i, y_i] 。

对于第 i 个查询，在所有满足 nums1[j] >= x_i 且 nums2[j] >= y_i 的下标 j (0 <= j < n) 中，找出 nums1[j] + nums2[j] 的 最大值 ，如果不存在满足条件的 j 则返回 -1 。

返回数组 answer ，其中 answer[i] 是第 i 个查询的答案。



示例 1：

输入：nums1 = [4,3,1,2], nums2 = [2,4,9,5], queries = [[4,1],[1,3],[2,5]]
输出：[6,10,7]
解释：
对于第 1 个查询：x_i = 4 且 y_i = 1 ，可以选择下标 j = 0 ，此时 nums1[j] >= 4 且 nums2[j] >= 1 。nums1[j] + nums2[j] 等于 6 ，可以证明 6 是可以获得的最大值。
对于第 2 个查询：x_i = 1 且 y_i = 3 ，可以选择下标 j = 2 ，此时 nums1[j] >= 1 且 nums2[j] >= 3 。nums1[j] + nums2[j] 等于 10 ，可以证明 10 是可以获得的最大值。
对于第 3 个查询：x_i = 2 且 y_i = 5 ，可以选择下标 j = 3 ，此时 nums1[j] >= 2 且 nums2[j] >= 5 。nums1[j] + nums2[j] 等于 7 ，可以证明 7 是可以获得的最大值。
因此，我们返回 [6,10,7] 。


示例 2：

输入：nums1 = [3,2,5], nums2 = [2,3,4], queries = [[4,4],[3,2],[1,1]]
输出：[9,9,9]
解释：对于这个示例，我们可以选择下标 j = 2 ，该下标可以满足每个查询的限制。


示例 3：

输入：nums1 = [2,1], nums2 = [2,3], queries = [[3,3]]
输出：[-1]
解释：示例中的查询 x_i = 3 且 y_i = 3 。对于每个下标 j ，都只满足 nums1[j] < x_i 或者 nums2[j] < y_i 。因此，不存在答案。




提示：


        nums1.length == nums2.length
        n == nums1.length
        1 <= n <= 10^5
        1 <= nums1[i], nums2[i] <= 10^9
        1 <= queries.length <= 10^5
        queries[i].length == 2
        x_i == queries[i][1]
        y_i == queries[i][2]
        1 <= x_i, y_i <= 10^9

解题提示：
1. 按 x 坐标降序排列 (x, y) 元组和查询。排序前记得记录查询的原始索引，以便按正确顺序返回答案。
2. 在回答查询 (min_x, min_y) 之前，将所有满足 x >= min_x 的 (x, y) 对加入某种数据结构中。
3. 使用一个单调递减的映射来存储 (y, x + y) 对。单调映射的键是递增的，值是递减的。插入 (y, x + y) 对时，删除所有满足 y' < y 且 x' + y' <= x + y 的 (y', x' + y') 对。
4. 使用二分查找确定插入位置（许多语言内置了该功能）。
5. 查询 y >= y' 范围内 (x + y) 的最大值时，使用二分查找找到第一个满足 y >= y' 的 (y, x + y) 对。由于映射的值是单调递减的，它的 x + y 值就是最大的。

https://leetcode.cn/problems/maximum-sum-queries/
"""

from bisect import bisect_right
from dataclasses import dataclass, field


@dataclass(slots=True)
class FenwickTree:
    _n: int
    _tree: list[int] = field(init=False)

    def __post_init__(self):
        self._tree = [-1] * self._n

    def update_max(self, pos: int, val: int):
        while pos < self._n:
            self._tree[pos] = max(self._tree[pos], val)
            pos += pos & -pos

    def prefix_max(self, pos: int) -> int:
        max_ = -1
        while pos:
            max_ = max(max_, self._tree[pos])
            pos -= pos & -pos
        return max_


class Solution:
    def maximumSumQueries(
        self, nums1: list[int], nums2: list[int], queries: list[list[int]]
    ) -> list[int]:
        pairs = sorted(((nums1[i], nums2[i]) for i in range(len(nums1))), reverse=True)
        query_with_index = sorted(((*query, i) for i, query in enumerate(queries)), reverse=True)
        nums2 = sorted(nums2, reverse=True)
        ft = FenwickTree(len(nums2) + 1)

        res = [-1] * len(queries)
        p_i = 0
        for x, y, i in query_with_index:
            while p_i < len(pairs) and (xi := pairs[p_i][0]) >= x:
                yi = pairs[p_i][1]
                ft.update_max(bisect_right(nums2, -yi, key=lambda a: -a), xi + yi)
                p_i += 1
            res[i] = ft.prefix_max(bisect_right(nums2, -y, key=lambda a: -a))
        return res


if __name__ == "__main__":
    cases = [
        ([4, 3, 1, 2], [2, 4, 9, 5], [[4, 1], [1, 3], [2, 5]]),  # [6,10,7]
        ([3, 2, 5], [2, 3, 4], [[4, 4], [3, 2], [1, 1]]),  # [9,9,9]
        ([2, 1], [2, 3], [[3, 3]]),  # [-1]
        ([1], [1], [[1, 1], [2, 1], [1, 2]]),  # [2, -1, -1]
    ]
    for nums1, nums2, queries in cases:
        print(Solution().maximumSumQueries(nums1, nums2, queries))
