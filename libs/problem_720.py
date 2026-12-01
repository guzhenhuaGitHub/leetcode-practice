class TrieNode:
    def __init__(self) -> None:
        self.children: dict[str, TrieNode] = {}
        self.is_word = False


class Trie:
    def __init__(self) -> None:
        self.root = TrieNode()

    def add(self, word: str) -> bool:
        node = self.root
        for char in word[:-1]:
            child = node.children.get(char)
            if child is None or not child.is_word:
                return False
            node = child

        char = word[-1]
        if char not in node.children:
            node.children[char] = TrieNode()

        node.children[char].is_word = True
        return True


class Solution:
    def longestWord(self, words: list[str]) -> str:
        buckets: list[list[str]] = [[] for _ in range(31)]
        for word in words:
            buckets[len(word)].append(word)

        trie = Trie()
        matched = ""

        for length in range(1, len(buckets)):
            for word in buckets[length]:
                if not trie.add(word):
                    continue

                if length > len(matched) or (length == len(matched) and word < matched):
                    matched = word

        return matched


if __name__ == "__main__":
    s = Solution()
    print(s.longestWord(["a", "banana", "app", "appl", "ap", "apply", "apple"]))
