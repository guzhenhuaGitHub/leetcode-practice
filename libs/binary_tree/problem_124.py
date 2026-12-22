"""
124. 二叉树中的最大路径和
难度：困难

二叉树中的 路径 被定义为一条节点序列，序列中每对相邻节点之间都存在一条边。同一个节点在一条路径序列中 至多出现一次 。该路径 至少包含一个 节点，且不一定经过根节点。

路径和 是路径中各节点值的总和。

给你一个二叉树的根节点 root ，返回其 最大路径和 。

示例 1：
https://assets.leetcode.com/uploads/2020/10/13/exx1.jpg
输入：root = [1,2,3]
输出：6
解释：最优路径是 2 -> 1 -> 3 ，路径和为 2 + 1 + 3 = 6

示例 2：
https://assets.leetcode.com/uploads/2020/10/13/exx2.jpg
输入：root = [-10,9,20,null,null,15,7]
输出：42
解释：最优路径是 15 -> 20 -> 7 ，路径和为 15 + 20 + 7 = 42

提示：
- 树中节点数目范围是 [1, 3 * 10^4]
- -1000 <= Node.val <= 1000

https://leetcode.cn/problems/binary-tree-maximum-path-sum/
"""

from enum import Enum, auto

from libs.binary_tree.tree_node import TreeNode


class Event(Enum):
    ENTER, LEAVE = auto(), auto()


# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right
class Solution:
    def maxPathSum(self, root: TreeNode | None) -> int:
        if not root:
            return 0
        events = [(Event.ENTER, root)]
        stack: list[tuple[int, int, int]] = []
        best = root.val

        while events:
            event, node = events.pop()
            match event:
                case Event.ENTER:
                    events.append((Event.LEAVE, node))
                    stack.append((node.val, node.val, 0))
                    if node.left:
                        events.append((Event.ENTER, node.left))
                    if node.right:
                        events.append((Event.ENTER, node.right))
                case Event.LEAVE:
                    val, sum, sub = stack.pop()
                    if best < sum:
                        best = sum
                    if stack:
                        pval, psum, psub = stack[-1]
                        contribution = max(0, val + sub)
                        psum += contribution
                        psub = max(psub, contribution)
                        stack[-1] = (pval, psum, psub)

        return best


if __name__ == "__main__":
    from collections import deque

    cases: list[list[int | None]] = [
        [1, 2, 3],  # 6
        [-10, 9, 20, None, None, 15, 7],  # 42
    ]
    for values in cases:
        assert values[0] is not None
        root = TreeNode(values[0])
        pending = deque([root])
        position = 1
        while pending and position < len(values):
            parent = pending.popleft()
            for side in ("left", "right"):
                if position >= len(values):
                    break
                value = values[position]
                position += 1
                if value is not None:
                    child = TreeNode(value)
                    setattr(parent, side, child)
                    pending.append(child)
        print(Solution().maxPathSum(root))
