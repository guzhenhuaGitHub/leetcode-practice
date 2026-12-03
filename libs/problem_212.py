"""
212. 单词搜索 II

给定一个 m x n 二维字符网格 board 和一个单词（字符串）列表 words，返回所有二维网格上的单词。

单词必须按照字母顺序，通过相邻的单元格内的字母构成，其中“相邻”单元格是那些水平相邻或垂直相邻的单元格。同一个单元格内的字母在一个单词中不允许被重复使用。

示例 1：
图片：https://assets.leetcode.com/uploads/2020/11/07/search1.jpg
输入：board = [["o","a","a","n"],["e","t","a","e"],["i","h","k","r"],["i","f","l","v"]], words = ["oath","pea","eat","rain"]
输出：["eat","oath"]

示例 2：
图片：https://assets.leetcode.com/uploads/2020/11/07/search2.jpg
输入：board = [["a","b"],["c","d"]], words = ["abcb"]
输出：[]

提示：
- m == board.length
- n == board[i].length
- 1 <= m, n <= 12
- board[i][j] 是一个小写英文字母
- 1 <= words.length <= 3 * 10^4
- 1 <= words[i].length <= 10
- words[i] 由小写英文字母组成
- words 中的所有字符串互不相同

https://leetcode.cn/problems/word-search-ii/
"""

from enum import Enum, auto


class TrieNode:
    __slots__ = ("children", "is_word")

    def __init__(self, segment: str = "") -> None:
        self.children: dict[str, TrieNode] = {}
        self.is_word = False


class State(Enum):
    NOT_FOUND = auto()
    IN_PATH = auto()
    FOUND = auto()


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

    def add(self, word: str):
        node = self.root

        for char in word:
            child = node.children.get(char)
            if not child:
                child = TrieNode(char)
                node.children[char] = child

            node = child
        node.is_word = True

    def search(self, word: str) -> State:
        node = self.root

        for char in word:
            child = node.children.get(char)

            if not child:
                return State.NOT_FOUND

            node = child
        return State.FOUND if node.is_word else State.IN_PATH

    def consume_word(self, node: TrieNode) -> bool:
        if not node.is_word:
            return False
        node.is_word = False
        return True

    def prune(self, parent: TrieNode, char: str) -> None:
        child = parent.children.get(char)
        if child is not None and not child.is_word and not child.children:
            del parent.children[char]


class Point:
    def __init__(self, x: int, y: int) -> None:
        self.x, self.y = x, y

    def __eq__(self, value: object) -> bool:
        if not isinstance(value, Point):
            return False
        return self.x == value.x and self.y == value.y

    def __hash__(self) -> int:
        return hash((self.x, self.y))

    def __repr__(self) -> str:
        return f"({self.x}, {self.y})"


class Solution:
    Marks = dict[Point, bool]
    Board = list[list[str]]

    def findWords(self, board: Board, words: list[str]) -> list[str]:
        trie = Trie()
        for word in words:
            trie.add(word)
        # print(trie)

        return self._hit(board, trie)

    def _hit(self, board: Board, trie: Trie) -> list[str]:
        paths: list[str] = []

        for row in range(len(board)):
            for col in range(len(board[0])):
                if not trie.root.children:
                    return paths

                origin = Point(row, col)
                paths.extend(
                    self._dfs(
                        board[row][col], origin, board, {origin: True}, trie, trie.root
                    )
                )

        return paths

    def _dfs(
        self,
        path: str,
        origin: Point,
        board: Board,
        marks: Marks,
        trie: Trie,
        node: TrieNode,
    ) -> list[str]:
        # print(path)
        char = board[origin.x][origin.y]
        child = node.children.get(char)
        if not child:
            return []

        paths = []
        if trie.consume_word(child):
            paths.append(path)

        rows, cols = len(board), len(board[0])
        x, y = origin.x, origin.y
        adjacents = []
        for dx, dy in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            if not child.children:
                break
            nx, ny = x + dx, y + dy
            if not (nx in range(rows) and ny in range(cols)):
                continue
            point = Point(nx, ny)
            if marks.get(point, False):
                continue
            adjacents.append(point)

        for point in adjacents:
            marks[point] = True
            paths.extend(
                self._dfs(
                    path + board[point.x][point.y], point, board, marks, trie, child
                )
            )
            marks[point] = False

        trie.prune(node, char)
        return paths


if __name__ == "__main__":
    s = Solution()
    # ["a"]
    print(s.findWords([["a"]], ["a"]))
    # [""]
    print(s.findWords([["a", "b"], ["c", "d"]], ["abcb"]))
    # ["acdb", "abdc"]
    print(s.findWords([["a", "b"], ["c", "d"]], ["ad", "acdb", "abdc", "aba"]))
    # ["aaaaaaaaaa"]
    print(s.findWords([["a"] * 12 for _ in range(12)], ["a" * 10, "b"]))
    # ["a", "aa", "aaaaaa"]
    print(
        s.findWords(
            [["a", "a", "a"], ["a", "a", "a"]], ["a", "aa", "aaaaaa", "aaaaaaa"]
        )
    )
    # ["acdb", "abdc"]
    print(s.findWords([["a", "b"], ["c", "d"]], ["ad", "acdb", "abdc", "aba"]))
