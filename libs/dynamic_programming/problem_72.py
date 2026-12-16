"""
72. 编辑距离
难度：中等

给你两个单词 word1 和 word2，请返回将 word1 转换成 word2 所使用的最少操作数。

你可以对一个单词进行如下三种操作：
- 插入一个字符
- 删除一个字符
- 替换一个字符

示例 1：
输入：word1 = "horse", word2 = "ros"
输出：3
解释：
horse -> rorse (将 'h' 替换为 'r')
rorse -> rose (删除 'r')
rose -> ros (删除 'e')

示例 2：
输入：word1 = "intention", word2 = "execution"
输出：5
解释：
intention -> inention (删除 't')
inention -> enention (将 'i' 替换为 'e')
enention -> exention (将 'n' 替换为 'x')
exention -> exection (将 'n' 替换为 'c')
exection -> execution (插入 'u')

提示：
0 <= word1.length, word2.length <= 500
word1 和 word2 由小写英文字母组成

https://leetcode.cn/problems/edit-distance/
"""


class Solution:
    def minDistance(self, word1: str, word2: str) -> int:
        len1, len2 = len(word1), len(word2)
        dp = [[0] * (len2 + 1) for _ in range(len1 + 1)]
        dp[0] = list(range(len2 + 1))

        for i in range(1, len1 + 1):
            dp[i][0] = i
            for j in range(1, len2 + 1):
                dp[i][j] = (
                    dp[i - 1][j - 1]
                    if word1[i - 1] == word2[j - 1]
                    else 1 + min(dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1])
                )
        return dp[len1][len2]


if __name__ == "__main__":
    cases = [
        ("horse", "ros"),  # 3
        ("intention", "execution"),  # 5
        ("", "a"),  # 1
    ]
    for word1, word2 in cases:
        print(Solution().minDistance(word1, word2))
