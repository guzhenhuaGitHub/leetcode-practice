"""
2179. 统计数组中好三元组数目
难度：困难

给你两个下标从 0 开始且长度为 n 的整数数组 nums1 和 nums2 ，两者都是
[0, 1, ..., n - 1] 的排列。

好三元组指的是 3 个互不相同的值，且它们在数组 nums1 和 nums2 中出现顺序保持一致。
换句话说，如果我们将 pos1_v 记为值 v 在 nums1 中出现的位置，pos2_v 为值 v 在
nums2 中的位置，那么一个好三元组定义为 0 <= x, y, z <= n - 1 ，且
pos1_x < pos1_y < pos1_z 和 pos2_x < pos2_y < pos2_z 都成立的 (x, y, z) 。

请你返回好三元组的总数目。

示例 1：
输入：nums1 = [2,0,1,3], nums2 = [0,1,2,3]
输出：1
解释：
总共有 4 个三元组 (x,y,z) 满足 pos1_x < pos1_y < pos1_z ，分别是
(2,0,1) ，(2,0,3) ，(2,1,3) 和 (0,1,3) 。
这些三元组中，只有 (0,1,3) 满足 pos2_x < pos2_y < pos2_z 。所以只有 1 个好三元组。

示例 2：
输入：nums1 = [4,0,1,3,2], nums2 = [4,1,0,2,3]
输出：4
解释：总共有 4 个好三元组 (4,0,3) ，(4,0,2) ，(4,1,3) 和 (4,1,2) 。

提示：
n == nums1.length == nums2.length
3 <= n <= 10^5
0 <= nums1[i], nums2[i] <= n - 1
nums1 和 nums2 是 [0, 1, ..., n - 1] 的排列。

解题提示：
1. 对于每个值 y，如何求出满足 x 在两个数组中都出现在 y 之前的值 x
   （0 ≤ x, y ≤ n - 1）的数量？
2. 同理，对于每个值 y，尝试找出满足以下条件的 z（0 ≤ y, z ≤ n - 1）的数量：
   在两个数组中，z 都出现在 y 之后。
3. 现在，对于每个值 y，统计以 y 作为中间元素时可以组成的好三元组的数量。

https://leetcode.cn/problems/count-good-triplets-in-an-array/
"""

from dataclasses import dataclass, field


@dataclass(slots=True)
class FenwickTree:
    n: int
    _tree: list[int] = field(init=False)

    def __post_init__(self):
        self._tree = [0] * self.n

    def update(self, pos: int, val: int):
        while pos < self.n:
            self._tree[pos] += val
            pos += pos & -pos

    def prefix_sum(self, pos: int) -> int:
        res = 0
        while pos:
            res += self._tree[pos]
            pos -= pos & -pos
        return res


class Solution:
    def goodTriplets(self, nums1: list[int], nums2: list[int]) -> int:
        ids2 = [0] * len(nums1)
        for i, num in enumerate(nums2):
            ids2[num] = i

        ft = FenwickTree(len(nums1) + 1)

        res = 0
        for i in range(len(nums1)):
            pos = ids2[nums1[i]] + 1
            left_count = ft.prefix_sum(pos - 1)
            right_count = (len(nums1) - pos) - (i - left_count)
            res += left_count * right_count
            ft.update(pos, 1)
        return res


if __name__ == "__main__":
    cases = [
        ([2, 0, 1, 3], [0, 1, 2, 3]),  # 1
        ([4, 0, 1, 3, 2], [4, 1, 0, 2, 3]),  # 4
    ]
    for nums1, nums2 in cases:
        print(Solution().goodTriplets(nums1, nums2))
