"""
738. 单调递增的数字

当且仅当每个相邻位数上的数字 x 和 y 满足 x <= y 时，我们称这个整数是单调递增的。

给定一个整数 n ，返回 小于或等于 n 的最大数字，且数字呈 单调递增 。

示例 1:

输入: n = 10
输出: 9

示例 2:

输入: n = 1234
输出: 1234

示例 3:

输入: n = 332
输出: 299

提示:

0 <= n <= 10^9

https://leetcode.cn/problems/monotone-increasing-digits/

解题提示：

1. 逐位构造答案，在每一步选择不超过 N 的最大数字。
"""

from functools import reduce


class Solution:
    def monotoneIncreasingDigits(self, n: int) -> int:
        digits = self._num_to_digits(n)
        fill_end = 0
        for i in range(1, len(digits)):
            if digits[i - 1] < digits[i]:
                fill_end = i
                digits[i] -= 1

        digits[:fill_end] = [9] * fill_end
        return self._digits_to_num(digits)

    def _num_to_digits(self, n: int) -> list[int]:
        digits: list[int] = []
        while n:
            digits.append(n % 10)
            n //= 10
        return digits or [0]

    def _digits_to_num(self, digits: list[int]) -> int:
        return reduce(lambda num, digit: num * 10 + digit, reversed(digits), 0)


if __name__ == "__main__":
    s = Solution()
    print(s.monotoneIncreasingDigits(10))  # 9
    print(s.monotoneIncreasingDigits(1234))  # 1234
    print(s.monotoneIncreasingDigits(332))  # 299
    print(s.monotoneIncreasingDigits(100))  # 99
