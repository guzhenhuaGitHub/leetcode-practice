"""
958. 二叉树的完全性检验
难度：中等

给你一棵二叉树的根节点 root ，请你判断这棵树是否是一棵 完全二叉树 。

在一棵 完全二叉树 中，除了最后一层外，所有层都被完全填满，并且最后一层中的所有节点都尽可能靠左。最后一层（第 h 层）中可以包含 1 到 2^h 个节点。

示例 1：
https://assets.leetcode.cn/aliyun-lc-upload/uploads/2018/12/15/complete-binary-tree-1.png
输入：root = [1,2,3,4,5,6]
输出：true
解释：最后一层前的每一层都是满的（即，节点值为 {1} 和 {2,3} 的两层），且最后一层中的所有节点（{4,5,6}）尽可能靠左。

示例 2：
https://assets.leetcode.cn/aliyun-lc-upload/uploads/2018/12/15/complete-binary-tree-2.png
输入：root = [1,2,3,4,5,null,7]
输出：false
解释：值为 7 的节点不满足条件「节点尽可能靠左」。

提示：
树中节点数目在范围 [1, 100] 内
1 <= Node.val <= 1000

https://leetcode.cn/problems/check-completeness-of-a-binary-tree/
"""

from libs.binary_tree.tree_node import TreeNode


# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right
class Solution:
    def isCompleteTree(self, root: TreeNode | None) -> bool:
        if not root:
            return False

        self.count = 0
        self.max_index = 0
        self.dfs(root, 0)
        return self.max_index == self.count - 1

    def dfs(self, node: TreeNode, i: int):
        self.count += 1
        self.max_index = max(self.max_index, i)
        if node.left:
            self.dfs(node.left, i * 2 + 1)
        if node.right:
            self.dfs(node.right, i * 2 + 2)


if __name__ == "__main__":
    from collections import deque

    cases: list[list[int | None]] = [
        [1, 2, 3, 4, 5, 6],  # True
        [1, 2, 3, 4, 5, None, 7],  # False
    ]
    for values in cases:
        root = TreeNode(values[0]) if values and values[0] is not None else None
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
        print(Solution().isCompleteTree(root))
