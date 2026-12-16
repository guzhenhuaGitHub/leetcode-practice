"""
139. 单词拆分
难度：中等

给你一个字符串 s 和一个字符串列表 wordDict 作为字典。如果可以利用字典中出现的一个或多个单词拼接出 s 则返回 true。

注意：不要求字典中出现的单词全部都使用，并且字典中的单词可以重复使用。

示例 1：
输入: s = "leetcode", wordDict = ["leet", "code"]
输出: true
解释: 返回 true 因为 "leetcode" 可以由 "leet" 和 "code" 拼接成。

示例 2：
输入: s = "applepenapple", wordDict = ["apple", "pen"]
输出: true
解释: 返回 true 因为 "applepenapple" 可以由 "apple" "pen" "apple" 拼接成。
    注意，你可以重复使用字典中的单词。

示例 3：
输入: s = "catsandog", wordDict = ["cats", "dog", "sand", "and", "cat"]
输出: false

提示：
1 <= s.length <= 300
1 <= wordDict.length <= 1000
1 <= wordDict[i].length <= 20
s 和 wordDict[i] 仅由小写英文字母组成
wordDict 中的所有字符串 互不相同

https://leetcode.cn/problems/word-break/
"""


class Solution:
    def wordBreak(self, s: str, wordDict: list[str]) -> bool:
        dp: dict[int, bool] = {0: True}
        for i in range(1, len(s) + 1):
            dp.setdefault(i, False)
            for word in wordDict:
                if i < len(word):
                    continue
                if not dp[i - len(word)]:
                    continue
                if s.startswith(word, i - len(word)):
                    dp[i] = True
                    break
        return dp[len(s)]


if __name__ == "__main__":
    cases = [
        ("leetcode", ["leet", "code"]),  # True
        ("applepenapple", ["apple", "pen"]),  # True
        ("catsandog", ["cats", "dog", "sand", "and", "cat"]),  # False
    ]
    for s, word_dict in cases:
        print(Solution().wordBreak(s, word_dict))
