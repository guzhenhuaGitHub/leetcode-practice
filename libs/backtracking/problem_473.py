"""
473. 火柴拼正方形
难度：中等

你将得到一个整数数组 matchsticks，其中 matchsticks[i] 是第 i 个火柴棒的长度。你要用所有的火柴棍拼成一个正方形。你不能折断任何一根火柴棒，但你可以把它们连在一起，而且每根火柴棒必须使用一次。

如果你能使这个正方形，则返回 true，否则返回 false。

示例 1：
https://assets.leetcode.com/uploads/2021/04/09/matchsticks1-grid.jpg
输入：matchsticks = [1,1,2,2,2]
输出：true
解释：能拼成一个边长为2的正方形，每边两根火柴。

示例 2：
输入：matchsticks = [3,3,3,3,4]
输出：false
解释：不能用所有火柴拼成一个正方形。

提示：
1 <= matchsticks.length <= 15
1 <= matchsticks[i] <= 10^8

解题提示：
1. 将火柴棒视为一个数组。能否将该数组划分为四个和相等的部分？
2. 每根火柴都可以作为 4 条边中的任意一条。我们不知道具体是哪一条。不妨尝试所有可能的选择！
3. 对于每根火柴，我们需要尝试将其分配到四条边中的某一条。可以使用递归来实现这一过程。
4. 在递归过程中，我们并不需要记录哪些火柴属于哪一条边，只需要记录 4 条边各自的长度。
5. 当所有火柴都用完时，只需检查四条边的长度。如果它们相等，就构成了一个正方形！

https://leetcode.cn/problems/matchsticks-to-square/
"""


class Solution:
    def makesquare(self, matchsticks: list[int]) -> bool:
        if (
            (length := len(matchsticks)) < 4
            or (total := sum(matchsticks)) % 4
            or max(matchsticks) > (edge_length := total // 4)
        ):
            return False
        return self._back_tracking(matchsticks, 2**length - 1, edge_length, {0: 0}) == 0

    def _back_tracking(
        self, matchsticks: list[int], mask: int, edge_length: int, dp: dict[int, int]
    ) -> int:
        if mask in dp:
            return dp[mask]

        for i in range(len(matchsticks)):
            if (
                not (mask & (1 << i))
                or (
                    edge := self._back_tracking(
                        matchsticks, mask ^ (1 << i), edge_length, dp
                    )
                )
                == -1
                or (new_edge := edge + matchsticks[i]) > edge_length
            ):
                continue
            dp[mask] = new_edge % edge_length
            return dp[mask]

        dp[mask] = -1
        return dp[mask]


if __name__ == "__main__":
    cases = [
        [1, 1, 2, 2, 2],  # True
        [3, 3, 3, 3, 4],  # False
        [10**8] * 15,  # False
        [
            7215807,
            6967211,
            5551998,
            6632092,
            2802439,
            821366,
            2465584,
            9415257,
            8663937,
            3976802,
            2850841,
            803069,
            2294462,
            8242205,
            9922998,
        ],  # False
    ]
    for matchsticks in cases:
        print(Solution().makesquare(matchsticks))
