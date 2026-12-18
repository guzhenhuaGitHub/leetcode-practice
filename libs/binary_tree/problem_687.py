"""
687. 最长同值路径
难度：中等

给定一个二叉树的 root ，返回 最长的路径的长度 ，这个路径中的 每个节点具有相同值 。这条路径可以经过也可以不经过根节点。

两个节点之间的路径长度 由它们之间的边数表示。

示例 1:
https://assets.leetcode.com/uploads/2020/10/13/ex1.jpg
输入：root = [5,4,5,1,1,5]
输出：2

示例 2:
https://assets.leetcode.com/uploads/2020/10/13/ex2.jpg
输入：root = [1,4,5,4,4,5]
输出：2

提示:
树的节点数的范围是 [0, 10^4]
-1000 <= Node.val <= 1000
树的深度将不超过 1000

https://leetcode.cn/problems/longest-univalue-path/
"""

from libs.binary_tree.tree_node import TreeNode


# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right
class Solution:
    def longestUnivaluePath(self, root: TreeNode | None) -> int:
        self._longest = 0
        if root:
            self._traversal(root)
        return self._longest

    def _traversal(self, node: TreeNode) -> int:
        if not node.left and not node.right:
            return 0
        left = self._traversal(node.left) if node.left else 0
        right = self._traversal(node.right) if node.right else 0
        left = left + 1 if node.left and node.val == node.left.val else 0
        right = right + 1 if node.right and node.val == node.right.val else 0
        self._longest = max(self._longest, left + right)
        return max(left, right)


if __name__ == "__main__":
    from collections import deque

    cases: list[list[int | None]] = [
        [5, 4, 5, 1, 1, 5],  # 2
        [1, 4, 5, 4, 4, 5],  # 2
        [0] * 10_000,  # 25
    ]
    for values in cases:
        root = TreeNode(values[0]) if values[0] is not None else None
        queue = deque([root]) if root is not None else deque()
        position = 1
        while queue and position < len(values):
            parent = queue.popleft()
            for side in ("left", "right"):
                if position >= len(values):
                    break
                value = values[position]
                position += 1
                if value is not None:
                    child = TreeNode(value)
                    setattr(parent, side, child)
                    queue.append(child)
        print(Solution().longestUnivaluePath(root))
