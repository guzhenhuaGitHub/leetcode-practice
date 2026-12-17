"""
1593. 拆分字符串使唯一子字符串的数目最大
难度：中等

给你一个字符串 s，请你拆分该字符串，并返回拆分后唯一子字符串的最大数目。

字符串 s 拆分后可以得到若干非空子字符串，这些子字符串连接后应当能够还原为原字符串。但是拆分出来的每个子字符串都必须是唯一的。

注意：子字符串是字符串中的一个连续字符序列。

示例 1：
输入：s = "ababccc"
输出：5
解释：一种最大拆分方法为 ['a', 'b', 'ab', 'c', 'cc']。像 ['a', 'b', 'a', 'b', 'c', 'cc'] 这样拆分不满足题目要求，因为其中的 'a' 和 'b' 都出现了不止一次。

示例 2：
输入：s = "aba"
输出：2
解释：一种最大拆分方法为 ['a', 'ba']。

示例 3：
输入：s = "aa"
输出：1
解释：无法进一步拆分字符串。

提示：
1 <= s.length <= 16
s 仅包含小写英文字母

解题提示：
1. 使用集合记录已使用的子串。
2. 尝试在每个位置枚举所有可能的子串，若无法完成分割则回溯。

https://leetcode.cn/problems/split-a-string-into-the-max-number-of-unique-substrings/
"""


class Solution:
    def maxUniqueSplit(self, s: str) -> int:
        return self._back_tracking(s, 0, set())

    def _back_tracking(self, s: str, offset: int, fragments: set[str]) -> int:
        if offset == len(s):
            return len(fragments)

        res = 0
        for end in range(offset + 1, len(s) + 1):
            if len(fragments) + 1 + (len(s) - end) <= res:
                break
            if (fragment := s[offset:end]) in fragments:
                continue

            fragments.add(fragment)
            res = max(res, self._back_tracking(s, end, fragments))
            fragments.remove(fragment)

        return res


if __name__ == "__main__":
    cases = [
        "ababccc",  # 5
        "aba",  # 2
        "aa",  # 1
    ]
    for s in cases:
        print(Solution().maxUniqueSplit(s))
