"""
1268. 搜索推荐系统
https://leetcode.cn/problems/search-suggestions-system/

给你一个产品数组 products 和一个字符串 searchWord ，products 数组中每个产品都是一个字符串。

请你设计一个推荐系统，在依次输入单词 searchWord 的每一个字母后，推荐 products 数组中前缀与
searchWord 相同的最多三个产品。如果前缀相同的可推荐产品超过三个，请按字典序返回最小的三个。

请你以二维列表的形式，返回在输入 searchWord 每个字母后相应的推荐产品的列表。

示例 1：

输入：products = ["mobile","mouse","moneypot","monitor","mousepad"], searchWord = "mouse"
输出：[
["mobile","moneypot","monitor"],
["mobile","moneypot","monitor"],
["mouse","mousepad"],
["mouse","mousepad"],
["mouse","mousepad"]
]
解释：按字典序排序后的产品列表是 ["mobile","moneypot","monitor","mouse","mousepad"]
输入 m 和 mo，由于所有产品的前缀都相同，所以系统返回字典序最小的三个产品 ["mobile","moneypot","monitor"]
输入 mou， mous 和 mouse 后系统都返回 ["mouse","mousepad"]

示例 2：

输入：products = ["havana"], searchWord = "havana"
输出：[["havana"],["havana"],["havana"],["havana"],["havana"],["havana"]]

示例 3：

输入：products = ["bags","baggage","banner","box","cloths"], searchWord = "bags"
输出：[["baggage","bags","banner"],["baggage","bags","banner"],["baggage","bags"],["bags"]]

示例 4：

输入：products = ["havana"], searchWord = "tatiana"
输出：[[],[],[],[],[],[],[]]

提示：

- 1 <= products.length <= 1000
- 1 <= Σ products[i].length <= 2 * 10^4
- products[i] 中所有的字符都是小写英文字母。
- 1 <= searchWord.length <= 1000
- searchWord 中所有字符都是小写英文字母。
"""


class TrieNode:
    __slots__ = ("segment", "children", "is_word")

    def __init__(self, segment: str = "") -> None:
        self.segment = segment
        self.children: dict[str, TrieNode] = {}
        self.is_word = False


class Trie:
    def __init__(self) -> None:
        self.root = TrieNode()

    def __str__(self) -> str:
        import json

        return json.dumps(
            self.root.children,
            default=lambda node: {
                "segment": node.segment,
                "children": node.children,
                "is_word": node.is_word,
            },
            indent=2,
        )

    def add(self, word: str) -> None:
        node = self.root
        length = len(word)
        offset = 0

        while offset < length:
            remaining = word[offset:]
            char = remaining[0]
            child = node.children.get(char)

            if not child:
                child = TrieNode(remaining)
                node.children[char] = child
                node = child
                break

            self._split_trie_node_if_needed(child, remaining)
            node = child
            offset += len(child.segment)

        node.is_word = True

    def suggest(self, word: str) -> list[str]:
        return sorted(self.iterate(self.root, word))[:3]

    def iterate(self, node: TrieNode, word: str, prefix="") -> list[str]:
        prefix += node.segment
        words = []

        if node.is_word and prefix.startswith(word):
            words.append(prefix)

        for child in node.children.values():
            words.extend(self.iterate(child, word, prefix))

        return words

    def _split_trie_node_if_needed(self, node: TrieNode, remaining: str):
        common_prefix = self._common_prefix(node.segment, remaining)
        if not common_prefix or node.segment == common_prefix:
            return

        segment_suffix = node.segment[len(common_prefix) :]

        suffix_node = TrieNode(segment_suffix)
        suffix_node.children, node.children = node.children, {}
        node.segment, node.children[segment_suffix[0]] = common_prefix, suffix_node

        suffix_node.is_word, node.is_word = node.is_word, False

    def _common_prefix(self, str1: str, str2: str) -> str:
        for i, (char1, char2) in enumerate(zip(str1, str2, strict=False)):
            if char1 != char2:
                return str1[:i]
        return str1[: min(len(str1), len(str2))]


class Solution:
    def suggestedProducts(
        self, products: list[str], searchWord: str
    ) -> list[list[str]]:
        trie = Trie()
        for product in products:
            trie.add(product)
            # print(product, trie)

        return [trie.suggest(searchWord[: i + 1]) for i in range(len(searchWord))]


if __name__ == "__main__":
    s = Solution()
    print(s.suggestedProducts(["bags", "baggage", "banner", "box", "cloths"], "bags"))
