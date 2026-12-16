"""
784. 字母大小写全排列
难度：中等

给定一个字符串 s，通过将字符串 s 中的每个字母转变大小写，我们可以获得一个新的字符串。

返回所有可能得到的字符串集合。以任意顺序返回输出。

示例 1：
输入：s = "a1b2"
输出：["a1b2", "a1B2", "A1b2", "A1B2"]

示例 2：
输入：s = "3z4"
输出：["3z4","3Z4"]

提示：
1 <= s.length <= 12
s 由小写英文字母、大写英文字母和数字组成

https://leetcode.cn/problems/letter-case-permutation/
"""


class Solution:
    def letterCasePermutation(self, s: str) -> list[str]:
        return self.back_tracking("", s)

    def back_tracking(self, prefix: str, suffix: str) -> list[str]:
        if not suffix:
            return [prefix]

        remain = suffix[1:]
        return (
            self.back_tracking(prefix + suffix[0].swapcase(), remain)
            + self.back_tracking(prefix + suffix[0], remain)
            if suffix[0].isalpha()
            else self.back_tracking(prefix + suffix[0], remain)
        )


if __name__ == "__main__":
    cases = [
        "a1b2",  # ["a1b2", "a1B2", "A1b2", "A1B2"]
        "3z4",  # ["3z4", "3Z4"]
        "Z",  # ['Z', 'z']
    ]
    for s in cases:
        print(Solution().letterCasePermutation(s))
