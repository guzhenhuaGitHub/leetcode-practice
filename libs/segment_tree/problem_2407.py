"""
2407. 最长递增子序列 II

给你一个整数数组 nums 和一个整数 k 。

找到 nums 中满足以下要求的最长子序列：

- 子序列严格递增
- 子序列中相邻元素的差值不超过 k 。

请你返回满足上述要求的最长子序列的长度。

子序列是从一个数组中删除部分元素后，剩余元素不改变顺序得到的数组。

示例 1：

输入：nums = [4,2,1,4,3,4,5,8,15], k = 3
输出：5
解释：
满足要求的最长子序列是 [1,3,4,5,8] 。
子序列长度为 5 ，所以我们返回 5 。
注意子序列 [1,3,4,5,8,15] 不满足要求，因为 15 - 8 = 7 大于 3 。

示例 2：

输入：nums = [7,4,5,1,8,12,4,7], k = 5
输出：4
解释：
满足要求的最长子序列是 [4,5,8,12] 。
子序列长度为 4 ，所以我们返回 4 。

示例 3：

输入：nums = [1,5], k = 1
输出：1
解释：
满足要求的最长子序列是 [1] 。
子序列长度为 1 ，所以我们返回 1 。

提示：

1 <= nums.length <= 10^5
1 <= nums[i], k <= 10^5

官方解题提示：

1. 可以考虑使用动态规划。定义 dp[i][val] 表示仅使用前 i + 1 个元素，且子序列最后一个元素等于 val 时的答案。
2. dp[i - 1] 和 dp[i] 之间，唯一可能变化的值只有 dp[i - 1][val] 和 dp[i][val]。
3. 尝试利用 dp[i - 1]，并结合子序列中倒数第二个元素必须落在特定范围内的性质，来计算 dp[i][val]。
4. 我们可以使用线段树求出 dp[i - 1] 在某个范围内的最大值。

https://leetcode.cn/problems/longest-increasing-subsequence-ii/
"""

from dataclasses import InitVar, dataclass, field


@dataclass(slots=True)
class SegmentNode:
    start: int
    end: int
    val: int = field(default=0)
    left: SegmentNode | None = field(init=False)
    right: SegmentNode | None = field(init=False)

    def __post_init__(self):
        if self.start == self.end:
            self.left = self.right = None
            return
        mid = (self.start + self.end) // 2
        self.left = SegmentNode(self.start, mid)
        self.right = SegmentNode(mid + 1, self.end)


@dataclass(slots=True)
class SegmentTree:
    start: InitVar[int]
    end: InitVar[int]
    root: SegmentNode = field(init=False)

    def __post_init__(self, start: int, end: int) -> None:
        self.root = SegmentNode(start, end)

    def update(self, val: int, num: int):
        self._update(self.root, val, num)

    def search(self, start: int, end: int) -> int:
        return self._search(self.root, start, end)

    def _update(self, node: SegmentNode | None, val: int, num: int):
        if not node or num not in range(node.start, node.end + 1):
            return

        if node.start == node.end:
            node.val = max(node.val, val)
            return

        assert node.left and node.right
        self._update(node.left, val, num)
        self._update(node.right, val, num)
        node.val = max(node.val, node.left.val, node.right.val, val)

    def _search(self, node: SegmentNode | None, start: int, end: int) -> int:
        if not node or end < node.start or node.end < start:
            return 0

        if start <= node.start <= node.end <= end:
            return node.val

        assert node.left and node.right
        return max(
            self._search(node.left, start, end), self._search(node.right, start, end)
        )


class Solution:
    def lengthOfLIS(self, nums: list[int], k: int) -> int:
        dp: dict[int, int] = {}
        tree = SegmentTree(0, max(nums))
        for num in nums:
            val = tree.search(num - k, num - 1) + 1
            dp[num] = val
            tree.update(val, num)
        return max(dp.values())


if __name__ == "__main__":
    nums = [7, 4, 5, 1, 8, 12, 4, 7]
    k = 5
    print(Solution().lengthOfLIS(nums, k))  # 5
