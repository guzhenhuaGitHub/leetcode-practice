"""
721. 账户合并
难度：中等

给定一个列表 accounts，每个元素 accounts[i] 是一个字符串列表，其中第一个元素 accounts[i][0] 是名称 (name)，其余元素是 emails 表示该账户的邮箱地址。

现在，我们想合并这些账户。如果两个账户都有一些共同的邮箱地址，则两个账户必定属于同一个人。请注意，即使两个账户具有相同的名称，它们也可能属于不同的人，因为人们可能具有相同的名称。一个人最初可以拥有任意数量的账户，但其所有账户都具有相同的名称。

合并账户后，按以下格式返回账户：每个账户的第一个元素是名称，其余元素是按字符 ASCII 顺序排列的邮箱地址。账户本身可以以任意顺序返回。

示例 1：
输入：accounts = [["John", "johnsmith@mail.com", "john00@mail.com"], ["John", "johnnybravo@mail.com"], ["John", "johnsmith@mail.com", "john_newyork@mail.com"], ["Mary", "mary@mail.com"]]
输出：[["John", 'john00@mail.com', 'john_newyork@mail.com', 'johnsmith@mail.com'], ["John", "johnnybravo@mail.com"], ["Mary", "mary@mail.com"]]
解释：
第一个和第二个 John 是同一个人，因为他们有共同的邮箱地址 "johnsmith@mail.com"。
第三个 John 和 Mary 是不同的人，因为他们的邮箱地址没有被其他帐户使用。
可以以任何顺序返回这些列表，例如答案 [['Mary'，'mary@mail.com']，['John'，'johnnybravo@mail.com']，
['John'，'john00@mail.com'，'john_newyork@mail.com'，'johnsmith@mail.com']] 也是正确的。

示例 2：
输入：accounts = [["Gabe","Gabe0@m.co","Gabe3@m.co","Gabe1@m.co"],["Kevin","Kevin3@m.co","Kevin5@m.co","Kevin0@m.co"],["Ethan","Ethan5@m.co","Ethan4@m.co","Ethan0@m.co"],["Hanzo","Hanzo3@m.co","Hanzo1@m.co","Hanzo0@m.co"],["Fern","Fern5@m.co","Fern1@m.co","Fern0@m.co"]]
输出：[["Ethan","Ethan0@m.co","Ethan4@m.co","Ethan5@m.co"],["Gabe","Gabe0@m.co","Gabe1@m.co","Gabe3@m.co"],["Hanzo","Hanzo0@m.co","Hanzo1@m.co","Hanzo3@m.co"],["Kevin","Kevin0@m.co","Kevin3@m.co","Kevin5@m.co"],["Fern","Fern0@m.co","Fern1@m.co","Fern5@m.co"]]

提示：
1 <= accounts.length <= 1000
2 <= accounts[i].length <= 10
1 <= accounts[i][j].length <= 30
accounts[i][0] 由英文字母组成
accounts[i][j] (for j > 0) 是有效的邮箱地址

解题提示：
1. 对于同一账户中的任意两个邮箱，在它们之间连一条边。本题实质是求该图的连通分量。

https://leetcode.cn/problems/accounts-merge/
"""

from dataclasses import dataclass, field


@dataclass(slots=True)
class UnionFind:
    _ancestor: dict[str, str] = field(default_factory=dict)
    _size: dict[str, int] = field(default_factory=dict)

    def union(self, a: str, b: str):
        ancestor_a = self.find(a)
        ancestor_b = self.find(b)
        if ancestor_a == ancestor_b:
            return
        smaller, bigger = (
            (ancestor_a, ancestor_b)
            if self._size.get(ancestor_a, 1) < self._size.get(ancestor_b, 1)
            else (ancestor_b, ancestor_a)
        )
        self._ancestor[smaller] = bigger
        self._size[bigger] = self._size.get(smaller, 1) + self._size.get(bigger, 1)

    def find(self, a: str) -> str:
        ancestor = a
        while (next := self._ancestor.get(ancestor, ancestor)) != ancestor:
            ancestor = next
        p = a
        while (next := self._ancestor.get(p, p)) != p:
            self._ancestor[p] = ancestor
            p = next
        return ancestor


class Solution:
    def accountsMerge(self, accounts: list[list[str]]) -> list[list[str]]:
        uf = UnionFind()
        for account in accounts:
            name, email, *emails = account
            for other in emails:
                uf.union(email, other)

        identity: dict[str, tuple[str, set[str]]] = {}
        for account in accounts:
            if (id := uf.find(account[1])) not in identity:
                identity[id] = (account[0], set())
            identity[id][1].update(account[1:])

        return [[name, *sorted(emails)] for name, emails in identity.values()]


if __name__ == "__main__":
    cases = [
        [
            ["John", "johnsmith@mail.com", "john00@mail.com"],
            ["John", "johnnybravo@mail.com"],
            ["John", "johnsmith@mail.com", "john_newyork@mail.com"],
            ["Mary", "mary@mail.com"],
        ],  # [["John", "john00@mail.com", "john_newyork@mail.com", "johnsmith@mail.com"], ["John", "johnnybravo@mail.com"], ["Mary", "mary@mail.com"]]
        [
            ["Gabe", "Gabe0@m.co", "Gabe3@m.co", "Gabe1@m.co"],
            ["Kevin", "Kevin3@m.co", "Kevin5@m.co", "Kevin0@m.co"],
            ["Ethan", "Ethan5@m.co", "Ethan4@m.co", "Ethan0@m.co"],
            ["Hanzo", "Hanzo3@m.co", "Hanzo1@m.co", "Hanzo0@m.co"],
            ["Fern", "Fern5@m.co", "Fern1@m.co", "Fern0@m.co"],
        ],  # [["Ethan", "Ethan0@m.co", "Ethan4@m.co", "Ethan5@m.co"], ["Gabe", "Gabe0@m.co", "Gabe1@m.co", "Gabe3@m.co"], ["Hanzo", "Hanzo0@m.co", "Hanzo1@m.co", "Hanzo3@m.co"], ["Kevin", "Kevin0@m.co", "Kevin3@m.co", "Kevin5@m.co"], ["Fern", "Fern0@m.co", "Fern1@m.co", "Fern5@m.co"]]
        [
            ["A", "g0_0@b.c", "g0_@b.c"],
            ["A", "g0_1@b.c", "g0_@b.c"],
        ],  # [['A', 'g0_0@b.c', 'g0_1@b.c', 'g0_@b.c']]
    ]
    for accounts in cases:
        print(Solution().accountsMerge(accounts))
