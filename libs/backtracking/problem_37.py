"""
37. 解数独
难度：困难

编写一个程序，通过填充空格来解决数独问题。

数独的解法需遵循如下规则：
1. 数字 1-9 在每一行只能出现一次。
2. 数字 1-9 在每一列只能出现一次。
3. 数字 1-9 在每一个以粗实线分隔的 3x3 宫内只能出现一次。（请参考示例图）

数独部分空格内已填入了数字，空白格用 '.' 表示。

示例 1：
https://assets.leetcode.cn/aliyun-lc-upload/uploads/2021/04/12/250px-sudoku-by-l2g-20050714svg.png
输入：board = [["5","3",".",".","7",".",".",".","."],["6",".",".","1","9","5",".",".","."],[".","9","8",".",".",".",".","6","."],["8",".",".",".","6",".",".",".","3"],["4",".",".","8",".","3",".",".","1"],["7",".",".",".","2",".",".",".","6"],[".","6",".",".",".",".","2","8","."],[".",".",".","4","1","9",".",".","5"],[".",".",".",".","8",".",".","7","9"]]
输出：[["5","3","4","6","7","8","9","1","2"],["6","7","2","1","9","5","3","4","8"],["1","9","8","3","4","2","5","6","7"],["8","5","9","7","6","1","4","2","3"],["4","2","6","8","5","3","7","9","1"],["7","1","3","9","2","4","8","5","6"],["9","6","1","5","3","7","2","8","4"],["2","8","7","4","1","9","6","3","5"],["3","4","5","2","8","6","1","7","9"]]
解释：输入的数独如上图所示，唯一有效的解决方案如下所示：
https://assets.leetcode.cn/aliyun-lc-upload/uploads/2021/04/12/250px-sudoku-by-l2g-20050714_solutionsvg.png

提示：
board.length == 9
board[i].length == 9
board[i][j] 是一位数字或者 '.'
题目数据保证输入数独仅有一个解

解题提示：
1. 对于每个单元格，填入一个合法的数字，并尝试求解剩余的空单元格。
2. 如果卡住了，请撤销（回溯）并尝试另一个有效数字。

https://leetcode.cn/problems/sudoku-solver/
"""

from dataclasses import dataclass, field


@dataclass(slots=True)
class Used:
    _board: list[list[str]]
    _rows: list[int] = field(init=False)
    _cols: list[int] = field(init=False)
    _blocks: list[int] = field(init=False)

    def __post_init__(self):
        self._rows = [0 for _ in range(9)]
        self._cols = [0 for _ in range(9)]
        self._blocks = [0 for _ in range(9)]

        for i in range(len(self._board)):
            for j in range(len(self._board)):
                if self._board[i][j] == ".":
                    continue
                self.add(int(self._board[i][j]), i, j)

    def has(self, e: int, i: int, j: int) -> bool:
        mask = 1 << e
        return bool(
            self._rows[i] & mask
            or self._cols[j] & mask
            or self._blocks[self._index_in_block(i, j)] & mask
        )

    def add(self, e: int, i: int, j: int):
        if self.has(e, i, j):
            return
        self._board[i][j] = str(e)
        mask = 1 << e
        self._rows[i] ^= mask
        self._cols[j] ^= mask
        self._blocks[self._index_in_block(i, j)] ^= mask

    def remove(self, e: int, i: int, j: int):
        if not self._board[i][j] == str(e):
            return
        self._board[i][j] = "."
        mask = 1 << e
        self._rows[i] ^= mask
        self._cols[j] ^= mask
        self._blocks[self._index_in_block(i, j)] ^= mask

    def best(self) -> tuple[int, int, int] | None:
        used_count, bi, bj = -1, 0, 0
        used_mask = 0
        for i in range(9):
            for j in range(9):
                if self._board[i][j] != ".":
                    continue
                _used_mask = self._used_mask(i, j)
                _used_count = _used_mask.bit_count()
                if _used_count > used_count:
                    used_mask, used_count, bi, bj = _used_mask, _used_count, i, j

        return (bi, bj, used_mask) if used_count > -1 else None

    def _used_mask(self, i: int, j: int) -> int:
        return self._rows[i] | self._cols[j] | self._blocks[self._index_in_block(i, j)]

    def _index_in_block(self, i: int, j: int) -> int:
        return (i // 3) * 3 + (j // 3)


class Solution:
    def solveSudoku(self, board: list[list[str]]) -> None:
        """
        Do not return anything, modify board in-place instead.
        """
        self._back_tracking(Used(board))

    def _back_tracking(self, used: Used) -> bool:
        if (best := used.best()) is None:
            return True
        i, j, mask = best
        if mask.bit_count() == 9:
            return False

        for d in range(1, 10):
            if mask & (1 << d):
                continue
            used.add(d, i, j)
            if self._back_tracking(used):
                return True
            used.remove(d, i, j)

        return False


if __name__ == "__main__":
    cases = [
        [
            list("53..7...."),
            list("6..195..."),
            list(".98....6."),
            list("8...6...3"),
            list("4..8.3..1"),
            list("7...2...6"),
            list(".6....28."),
            list("...419..5"),
            list("....8..79"),
        ],  # [["5","3","4","6","7","8","9","1","2"],["6","7","2","1","9","5","3","4","8"],["1","9","8","3","4","2","5","6","7"],["8","5","9","7","6","1","4","2","3"],["4","2","6","8","5","3","7","9","1"],["7","1","3","9","2","4","8","5","6"],["9","6","1","5","3","7","2","8","4"],["2","8","7","4","1","9","6","3","5"],["3","4","5","2","8","6","1","7","9"]]
    ]
    for board in cases:
        Solution().solveSudoku(board)
        print(board)
