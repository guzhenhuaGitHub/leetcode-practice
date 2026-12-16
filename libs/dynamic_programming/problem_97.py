"""
97. 交错字符串
难度：中等

给定三个字符串 s1、s2、s3，请你帮忙验证 s3 是否是由 s1 和 s2 交错组成的。

两个字符串 s 和 t 交错的定义与过程如下，其中每个字符串都会被分割成若干非空子字符串：
- s = s₁ + s₂ + ... + sₙ
- t = t₁ + t₂ + ... + tₘ
- |n - m| <= 1
- 交错是 s₁ + t₁ + s₂ + t₂ + s₃ + t₃ + ... 或者 t₁ + s₁ + t₂ + s₂ + t₃ + s₃ + ...

注意：a + b 意味着字符串 a 和 b 连接。

示例 1：
https://assets.leetcode.com/uploads/2020/09/02/interleave.jpg
输入：s1 = "aabcc", s2 = "dbbca", s3 = "aadbbcbcac"
输出：true

示例 2：
输入：s1 = "aabcc", s2 = "dbbca", s3 = "aadbbbaccc"
输出：false

示例 3：
输入：s1 = "", s2 = "", s3 = ""
输出：true

提示：
0 <= s1.length, s2.length <= 100
0 <= s3.length <= 200
s1、s2、和 s3 都由小写英文字母组成

进阶：您能否仅使用 O(s2.length) 额外的内存空间来解决它？

https://leetcode.cn/problems/interleaving-string/
"""


class Solution:
    def isInterleave(self, s1: str, s2: str, s3: str) -> bool:
        len1, len2 = len(s1), len(s2)

        if len1 + len2 != len(s3):
            return False

        dp = [[False] * (len2 + 1) for _ in range(len1 + 1)]
        dp[0][0] = True
        for i in range(max(len1, len2)):
            if i < len1 and s1[i] == s3[i] and dp[i][0]:
                dp[i + 1][0] = True
            if i < len2 and s2[i] == s3[i] and dp[0][i]:
                dp[0][i + 1] = True

        for i in range(1, len1 + 1):
            for j in range(1, len2 + 1):
                dp[i][j] = (s3[i + j - 1] == s1[i - 1] and dp[i - 1][j]) or (
                    s3[i + j - 1] == s2[j - 1] and dp[i][j - 1]
                )

        return dp[len1][len2]


if __name__ == "__main__":
    cases = [
        ("aabcc", "dbbca", "aadbbcbcac"),  # True
        ("aabcc", "dbbca", "aadbbbaccc"),  # False
        ("", "", ""),  # True
        ("", "", "a"),  # False
    ]
    for s1, s2, s3 in cases:
        print(Solution().isInterleave(s1, s2, s3))
