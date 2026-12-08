"""
739. 每日温度

给定一个整数数组 temperatures ，表示每天的温度，返回一个数组 answer ，其中 answer[i] 是指对于第 i 天，下一个更高温度出现在几天后。如果气温在这之后都不会升高，请在该位置用 0 来代替。

示例 1:

输入: temperatures = [73,74,75,71,69,72,76,73]
输出: [1,1,4,2,1,1,0,0]

示例 2:

输入: temperatures = [30,40,50,60]
输出: [1,1,1,0]

示例 3:

输入: temperatures = [30,60,90]
输出: [1,1,0]

提示：

1 <= temperatures.length <= 10^5
30 <= temperatures[i] <= 100

官方解题提示：

1. 如果今天的温度是 70，那么未来更高的温度必然是 71, 72, ..., 99 或 100。我们可以记录这些温度下一次出现的时间。

https://leetcode.cn/problems/daily-temperatures/
"""


class Solution:
    def dailyTemperatures(self, temperatures: list[int]) -> list[int]:
        stack: list[int] = []
        res = [0] * len(temperatures)
        for i, temp in enumerate(temperatures):
            while stack and temperatures[stack[-1]] < temp:
                last_i = stack.pop()
                res[last_i] = i - last_i
            stack.append(i)
        return res


if __name__ == "__main__":
    temperatures = [73, 74, 75, 71, 69, 72, 76, 73]  # [1,1,4,2,1,1,0,0]
    # temperatures = [70, 70, 71]
    print(Solution().dailyTemperatures(temperatures))
