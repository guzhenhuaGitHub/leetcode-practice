"""
839. 相似字符串组
难度：困难

如果交换字符串 X 中的两个不同位置的字母，使得它和字符串 Y 相等，那么称 X 和 Y 两个字符串相似。如果这两个字符串本身是相等的，那它们也是相似的。

例如，"tars" 和 "rats" 是相似的 (交换 0 与 2 的位置)；"rats" 和 "arts" 也是相似的，但是 "star" 不与 "tars"，"rats"，或 "arts" 相似。

总之，它们通过相似性形成了两个关联组：{"tars", "rats", "arts"} 和 {"star"}。注意，"tars" 和 "arts" 是在同一组中，即使它们并不相似。形式上，对每个组而言，要确定一个单词在组中，只需要这个词和该组中至少一个单词相似。

给你一个字符串列表 strs。列表中的每个字符串都是 strs 中其它所有字符串的一个字母异位词。请问 strs 中有多少个相似字符串组？

示例 1：
输入：strs = ["tars","rats","arts","star"]
输出：2

示例 2：
输入：strs = ["omv","ovm"]
输出：1

提示：
1 <= strs.length <= 300
1 <= strs[i].length <= 300
strs[i] 只包含小写字母。
strs 中的所有单词都具有相同的长度，且是彼此的字母异位词。

https://leetcode.cn/problems/similar-string-groups/
"""

from dataclasses import InitVar, dataclass, field


@dataclass(slots=True)
class UnionFind:
    _len: InitVar[int]
    _an: list[int] = field(init=False)
    _size: list[int] = field(init=False)

    def __post_init__(self, _len: int):
        self._an = list(range(_len))
        self._size = [1] * _len

    def union(self, a: int, b: int):
        if (an_a := self.find(a)) == (an_b := self.find(b)):
            return
        smaller, bigger = (
            (an_a, an_b)
            if (sz_a := self._size[an_a]) < (sz_b := self._size[an_b])
            else (an_b, an_a)
        )
        self._an[smaller] = bigger
        self._size[bigger] = sz_a + sz_b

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
    def numSimilarGroups(self, strs: list[str]) -> int:
        res = len(strs)
        uf = UnionFind(len(strs))
        for i in range(len(strs)):
            for j in range(i + 1, len(strs)):
                if uf.find(i) == uf.find(j):
                    continue
                if self._is_similar(strs[i], strs[j]):
                    uf.union(i, j)
                    res -= 1
                if res == 1:
                    return 1
        return res

    def _is_similar(self, a: str, b: str) -> bool:
        res = 0
        for i in range(len(a)):
            if a[i] != b[i]:
                res += 1
                if res > 2:
                    break
        return res == 2 or res == 0


if __name__ == "__main__":
    cases = [
        ["tars", "rats", "arts", "star"],  # 2
        ["omv", "ovm"],  # 1
    ]
    for strs in cases:
        print(Solution().numSimilarGroups(strs))
