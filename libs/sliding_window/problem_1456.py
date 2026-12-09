"""
1456. 定长子串中元音的最大数目

给你字符串 s 和整数 k 。

请返回字符串 s 中长度为 k 的单个子字符串中可能包含的最大元音字母数。

英文中的 元音字母 为（a, e, i, o, u）。

示例 1：

输入：s = "abciiidef", k = 3
输出：3
解释：子字符串 "iii" 包含 3 个元音字母。

示例 2：

输入：s = "aeiou", k = 2
输出：2
解释：任意长度为 2 的子字符串都包含 2 个元音字母。

示例 3：

输入：s = "leetcode", k = 3
输出：2
解释："lee"、"eet" 和 "ode" 都包含 2 个元音字母。

示例 4：

输入：s = "rhythms", k = 4
输出：0
解释：字符串 s 中不含任何元音字母。

示例 5：

输入：s = "tryhard", k = 4
输出：1

提示：

1 <= s.length <= 10^5
s 由小写英文字母组成
1 <= k <= s.length

官方解题提示：

1. 维护一个大小为 k 的滑动窗口，并记录其中元音字母的数量。
2. 滑动窗口，并在移动过程中更新元音字母的数量。答案即为所有窗口中元音字母数量的最大值。

https://leetcode.cn/problems/maximum-number-of-vowels-in-a-substring-of-given-length/
"""


class Solution:
    def maxVowels(self, s: str, k: int) -> int:
        vowels = set(["a", "e", "i", "o", "u"])
        max_count = count = 0
        for i, char in enumerate(s):
            if char in vowels:
                count += 1
            if i - k >= 0 and s[i - k] in vowels:
                count -= 1
            max_count = max(max_count, count)
        return max_count


if __name__ == "__main__":
    s = Solution()
    print(s.maxVowels(s="abciiidef", k=3))  # 3
    print(s.maxVowels("aeiou", k=2))  # 2
    print(s.maxVowels(s="leetcode", k=3))  # 2
    print(s.maxVowels(s="rhythms", k=4))  # 0
    print(s.maxVowels(s="tryhard", k=4))  # 1
