"""
1202. 交换字符串中的元素
难度：中等

给你一个字符串 s，以及该字符串中的一些「索引对」数组 pairs，其中 pairs[i] = [a, b] 表示字符串中的两个索引（编号从 0 开始）。

你可以 任意多次交换 在 pairs 中任意一对索引处的字符。

返回在经过若干次交换后，s 可以变成的按字典序最小的字符串。

示例 1:
输入：s = "dcab", pairs = [[0,3],[1,2]]
输出："bacd"
解释：
交换 s[0] 和 s[3], s = "bcad"
交换 s[1] 和 s[2], s = "bacd"

示例 2：
输入：s = "dcab", pairs = [[0,3],[1,2],[0,2]]
输出："abcd"
解释：
交换 s[0] 和 s[3], s = "bcad"
交换 s[0] 和 s[2], s = "acbd"
交换 s[1] 和 s[2], s = "abcd"

示例 3：
输入：s = "cba", pairs = [[0,1],[1,2]]
输出："abc"
解释：
交换 s[0] 和 s[1], s = "bca"
交换 s[1] 和 s[2], s = "bac"
交换 s[0] 和 s[1], s = "abc"

提示：
1 <= s.length <= 10^5
0 <= pairs.length <= 10^5
0 <= pairs[i][0], pairs[i][1] < s.length
s 中只含有小写英文字母

解题提示：
1. 不妨将其视为图论问题。
2. 将每对索引视为图中的连通节点。对于一个连通分量中的索引，你可以进行什么操作？
3. 我们可以对每个连通分量分别排序，从而得到字典序最小的字符串。

https://leetcode.cn/problems/smallest-string-with-swaps/
"""

from collections import Counter
from dataclasses import InitVar, dataclass, field


@dataclass(slots=True)
class UnionFind:
    _len: InitVar[int]
    _an: list[int] = field(init=False)
    _size: list[int] = field(init=False)

    def __post_init__(self, _len: int):
        self._an = [i for i in range(_len)]
        self._size = [1] * _len

    def union(self, a: int, b: int):
        if (ana := self.find(a)) == (anb := self.find(b)):
            return
        smaller, bigger = (
            (ana, anb) if (sza := self._size[ana]) < (szb := self._size[anb]) else (anb, ana)
        )
        self._an[smaller] = bigger
        self._size[bigger] = self._size[smaller] + self._size[bigger]

    def find(self, a: int):
        an = a
        while (next := self._an[an]) != an:
            an = next
        p = a
        while (next := self._an[p]) != p:
            self._an[p] = an
            p = next
        return an


class Solution:
    def smallestStringWithSwaps(self, s: str, pairs: list[list[int]]) -> str:
        uf = UnionFind(len(s))
        for a, b in pairs:
            uf.union(a, b)

        groups: dict[int, tuple[Counter[str], list[str]]] = {}
        for i, c in enumerate(s):
            if (k := uf.find(i)) not in groups:
                groups[k] = (Counter(), [])
            groups[k][0][c] += 1

        for k in groups:
            groups[k][1].extend(sorted(groups[k][0], reverse=True))

        return "".join(self._get_min(groups, uf.find(i)) for i in range(len(s)))

    def _get_min(self, groups: dict[int, tuple[Counter[str], list[str]]], i: int) -> str:
        cnt, chrs = groups[i]
        chr = chrs[-1]
        cnt[chr] -= 1
        if cnt[chr] == 0:
            chrs.pop()
        return chr


if __name__ == "__main__":
    cases = [
        ("dcab", [[0, 3], [1, 2]]),  # "bacd"
        ("dcab", [[0, 3], [1, 2], [0, 2]]),  # "abcd"
        ("cba", [[0, 1], [1, 2]]),  # "abc"
        ("aaaa", [[0, 1], [1, 2], [2, 3]]),  # "aaaa"
        ("cba", [[0, 1], [1, 2]]),  # "abc"
    ]
    for s, pairs in cases:
        print(Solution().smallestStringWithSwaps(s, pairs))
