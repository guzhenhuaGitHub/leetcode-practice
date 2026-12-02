"""
745. 前缀和后缀搜索
https://leetcode.cn/problems/prefix-and-suffix-search/

设计一个包含一些单词的特殊词典，并能够通过前缀和后缀来检索单词。

实现 WordFilter 类：

- WordFilter(string[] words) 使用词典中的单词 words 初始化对象。
- f(string pref, string suff) 返回词典中具有前缀 pref 和后缀 suff 的单词的下标。
  如果存在不止一个满足要求的下标，返回其中 最大的下标 。如果不存在这样的单词，返回 -1 。

示例：

输入
["WordFilter", "f"]
[[["apple"]], ["a", "e"]]
输出
[null, 0]
解释
WordFilter wordFilter = new WordFilter(["apple"]);
wordFilter.f("a", "e"); // 返回 0 ，因为下标为 0 的单词：前缀 prefix = "a" 且 后缀 suffix = "e" 。

提示：

- 1 <= words.length <= 10^4
- 1 <= words[i].length <= 7
- 1 <= pref.length, suff.length <= 7
- words[i]、pref 和 suff 仅由小写英文字母组成
- 最多对函数 f 执行 10^4 次调用
"""


class TrieNode:
    __slots__ = ("segment", "children", "weight")

    def __init__(self, segment: str = "") -> None:
        self.segment = segment
        self.children: dict[str, TrieNode] = {}
        self.weight = -1


class Trie:
    def __init__(self) -> None:
        self.root = TrieNode()

    def add(self, word: str, weight: int):
        offset, length, node = 0, len(word), self.root

        while offset < length:
            char, remaining = word[offset], word[offset:]
            child = node.children.get(char)
            if not child:
                child = TrieNode(remaining)
                node.children[char] = child
                node = child
                node.weight = weight
                break

            self._split_node_if_needed(child, remaining)
            offset += len(child.segment)
            node = child
            node.weight = weight

    def search(self, word: str) -> int:
        node, offset, length = self.root, 0, len(word)
        while offset < length:
            child = node.children.get(word[offset])
            if not child:
                return -1

            if length - offset < len(child.segment):
                return child.weight if child.segment.startswith(word[offset:]) else -1

            if not word.startswith(child.segment, offset):
                return -1

            offset += len(child.segment)
            node = child

        return node.weight

    def _split_node_if_needed(self, node: TrieNode, remaining: str):
        if remaining.startswith(node.segment):
            return

        common_prefix = self._common_prefix(node.segment, remaining)
        if not common_prefix:
            return

        trailing_segment = node.segment[len(common_prefix) :]
        trailing_node = TrieNode(trailing_segment)
        trailing_node.children, trailing_node.weight = node.children, node.weight
        node.segment, node.children, node.weight = common_prefix, {}, -1
        node.children[trailing_segment[0]] = trailing_node

    def _common_prefix(self, str1: str, str2: str):
        for i, (c1, c2) in enumerate(zip(str1, str2, strict=False)):
            if c1 != c2:
                return str1[:i]
        return str1[: min(len(str1), len(str2))]


class WordFilter:
    def __init__(self, words: list[str]):
        self.symbol = "{"
        self.trie = Trie()
        weights = {word: index for index, word in enumerate(words)}
        for weight, word in enumerate(words):
            if weight != weights[word]:
                continue

            joined_word = f"{word}{self.symbol}{word}"
            for i in range(len(word)):
                self.trie.add(joined_word[i:], weight)

    def f(self, pref: str, suff: str) -> int:
        return self.trie.search(f"{suff}{self.symbol}{pref}")


# Your WordFilter object will be instantiated and called as such:
# obj = WordFilter(words)
# param_1 = obj.f(pref,suff)

if __name__ == "__main__":
    # words, search = ["a"], [("a", "a"), ("b", "a"), ("a", "b")]
    # words, search = ["aza", "aaa"], [("a", "a")]
    # words, search = ["apple"], [("ap", "le")]
    words, search = ["apple"], [("a", "e")]
    obj = WordFilter(words)
    print(obj.trie)
    for pref, suff in search:
        param_1 = obj.f(pref, suff)
        print(param_1)
