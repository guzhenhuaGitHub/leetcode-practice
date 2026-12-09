"""
76. 最小覆盖子串

给定两个字符串 s 和 t，长度分别是 m 和 n，返回 s 中的最短窗口子串，
使得该子串包含 t 中的每一个字符（包括重复字符）。如果没有这样的子串，返回空字符串 ""。

测试用例保证答案唯一。

示例 1：

输入：s = "ADOBECODEBANC", t = "ABC"
输出："BANC"
解释：最小覆盖子串 "BANC" 包含来自字符串 t 的 'A'、'B' 和 'C'。

示例 2：

输入：s = "a", t = "a"
输出："a"
解释：整个字符串 s 是最小覆盖子串。

示例 3:

输入: s = "a", t = "aa"
输出: ""
解释: t 中两个字符 'a' 均应包含在 s 的子串中，
因此没有符合条件的子字符串，返回空字符串。

提示：

m == s.length
n == t.length
1 <= m, n <= 10^5
s 和 t 由英文字母组成

进阶：

你能设计一个在 O(m + n) 时间内解决此问题的算法吗？

解题提示：

1. 使用双指针在 s 中维护一个滑动窗口，使其包含 t 中的所有字符。
2. 扩展右指针，直到覆盖 t 中的所有字符。
3. 当所有字符都被覆盖后，移动左指针并确保所有字符仍被覆盖，以缩小子数组的大小。
4. 继续扩展左右指针，直到遍历完 s。

https://leetcode.cn/problems/minimum-window-substring/
"""

from collections import Counter


class Solution:
    def minWindow(self, s: str, t: str) -> str:
        need, missing, left = Counter(t), len(t), 0
        res: tuple[int, int] | None = None
        for right, char in enumerate(s):
            if need[char] > 0:
                missing -= 1
            need[char] -= 1
            while missing == 0:
                if res is None or res[1] - res[0] + 1 > right - left + 1:
                    res = (left, right)
                poped = s[left]
                need[poped] += 1
                if need[poped] > 0:
                    missing += 1
                left += 1
        return s[res[0] : res[1] + 1] if res else ""


if __name__ == "__main__":
    s = Solution()
    print(s.minWindow(s="ADOBECODEBANC", t="ABC"))  # "BANC"
    print(s.minWindow(s="a", t="a"))  # "a"
    print(s.minWindow(s="a", t="aa"))  # ""
