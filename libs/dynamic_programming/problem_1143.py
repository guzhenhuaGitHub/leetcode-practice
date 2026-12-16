"""
1143. 最长公共子序列
难度：中等

给定两个字符串 text1 和 text2，返回这两个字符串的最长 公共子序列 的长度。如果不存在 公共子序列，返回 0。

一个字符串的 子序列 是指这样一个新的字符串：它是由原字符串在不改变字符的相对顺序的情况下删除某些字符（也可以不删除任何字符）后组成的新字符串。

例如，"ace" 是 "abcde" 的子序列，但 "aec" 不是 "abcde" 的子序列。

两个字符串的 公共子序列 是这两个字符串所共同拥有的子序列。

示例 1：
输入：text1 = "abcde", text2 = "ace"
输出：3
解释：最长公共子序列是 "ace"，它的长度为 3。

示例 2：
输入：text1 = "abc", text2 = "abc"
输出：3
解释：最长公共子序列是 "abc"，它的长度为 3。

示例 3：
输入：text1 = "abc", text2 = "def"
输出：0
解释：两个字符串没有公共子序列，返回 0。

提示：
1 <= text1.length, text2.length <= 1000
text1 和 text2 仅由小写英文字符组成。

解题提示：
1. 尝试动态规划。 令 DP[i][j] 表示 text1[0 ... i] 与 text2[0 ... j] 的最长公共子序列。
2. 若 text1[i] == text2[j]，则 DP[i][j] = DP[i - 1][j - 1] + 1；否则，DP[i][j] = max(DP[i - 1][j], DP[i][j - 1])。

https://leetcode.cn/problems/longest-common-subsequence/
"""


class Solution:
    def longestCommonSubsequence(self, text1: str, text2: str) -> int:
        len1, len2 = len(text1), len(text2)
        dp = [[0] * len2 for _ in range(len1)]

        def dp_value(i, j):
            return dp[i][j] if i >= 0 and j >= 0 else 0

        for i in range(len1):
            for j in range(len2):
                dp[i][j] = (
                    dp_value(i - 1, j - 1) + 1
                    if text1[i] == text2[j]
                    else max(dp_value(i - 1, j), dp_value(i, j - 1))
                )
        return dp[len1 - 1][len2 - 1]


if __name__ == "__main__":
    cases = [
        ("abcde", "ace"),  # 3
        ("abc", "abc"),  # 3
        ("abc", "def"),  # 0
    ]
    for text1, text2 in cases:
        print(Solution().longestCommonSubsequence(text1, text2))
