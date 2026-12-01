from pydantic import BaseModel, Field, model_serializer


class TrieNode(BaseModel):
    key: str | None = None
    children: dict[str, "TrieNode"] = Field(default_factory=dict)
    is_word: bool = False

    @model_serializer
    def serializer(self) -> dict[str, object]:
        return {"childre": self.children, "is_word": self.is_word}


class WordDictionary(BaseModel):
    root: TrieNode = Field(default_factory=TrieNode)

    def addWord(self, word: str) -> None:
        node = self.root

        for char in word:
            if char not in node.children:
                node.children[char] = TrieNode(key=char)
            node = node.children[char]

        node.is_word = True

    def search(self, word: str) -> bool:
        # print(f"search {word}")
        return self.match(self.root, word)

    def match(self, node: TrieNode, word: str) -> bool:
        if not word:
            return node.is_word

        char, remaining = word[0], word[1:]

        if char == ".":
            return any(self.match(child, remaining) for child in node.children.values())

        child = node.children.get(char)
        return child is not None and self.match(child, remaining)


# Your WordDictionary object will be instantiated and called as such:
# obj = WordDictionary()
# obj.addWord(word)
# param_2 = obj.search(word)

if __name__ == "__main__":
    # Your WordDictionary object will be instantiated and called as such:
    obj = WordDictionary()
    obj.addWord("a")
    # obj.addWord("dad")
    # obj.addWord("mad")
    print(obj.search(".."))
    print(obj.model_dump_json(indent=2))
