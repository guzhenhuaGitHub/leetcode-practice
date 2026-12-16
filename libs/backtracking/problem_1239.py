"""
1239. 串联字符串的最大长度
难度：中等

给定一个字符串数组 arr，字符串 s 是将 arr 的含有不同字母的子序列字符串连接所得的字符串。

请返回所有可行解 s 中最长长度。

子序列是一种可以从另一个数组派生而来的数组，通过删除某些元素或不删除元素而不改变其余元素的顺序。

示例 1：
输入：arr = ["un","iq","ue"]
输出：4
解释：所有可能的串联组合是：
- ""
- "un"
- "iq"
- "ue"
- "uniq" ("un" + "iq")
- "ique" ("iq" + "ue")
最大长度为 4。

示例 2：
输入：arr = ["cha","r","act","ers"]
输出：6
解释：可能的解答有 "chaers" 和 "acters"。

示例 3：
输入：arr = ["abcdefghijklmnopqrstuvwxyz"]
输出：26

提示：
1 <= arr.length <= 16
1 <= arr[i].length <= 26
arr[i] 中只含有小写英文字母

解题提示：
1. 尝试所有组合，并用掩码记录已使用的字符。
2. 可以使用动态规划。

https://leetcode.cn/problems/maximum-length-of-a-concatenated-string-with-unique-characters/
"""


class Solution:
    def maxLength(self, arr: list[str]) -> int:
        return self.back_track(set(), arr)

    def back_track(self, used: set[str], remain_arr: list[str]) -> int:
        if not remain_arr:
            return len(used)

        head, *tail = remain_arr

        return max(
            self.back_track(union, tail)
            if len(union := used.union(head)) == len(used) + len(head)
            else 0,
            self.back_track(used, tail),
        )


if __name__ == "__main__":
    cases = [
        ["un", "iq", "ue"],  # 4
        ["cha", "r", "act", "ers"],  # 6
        ["abcdefghijklmnopqrstuvwxyz"],  # 26
        ["aa", "bb", "cc"],  # 0
        ["ab", "bc", "cd"],  # 4
    ]
    for arr in cases:
        print(Solution().maxLength(arr))
