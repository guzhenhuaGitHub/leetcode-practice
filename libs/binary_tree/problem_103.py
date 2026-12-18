"""
103. 二叉树的锯齿形层序遍历
难度：中等

给你二叉树的根节点 root ，返回其节点值的 锯齿形层序遍历 。（即先从左往右，再从右往左进行下一层遍历，以此类推，层与层之间交替进行）。

示例 1：
https://assets.leetcode.com/uploads/2021/02/19/tree1.jpg
输入：root = [3,9,20,null,null,15,7]
输出：[[3],[20,9],[15,7]]

示例 2：
输入：root = [1]
输出：[[1]]

示例 3：
输入：root = []
输出：[]

提示：
树中节点数目在范围 [0, 2000] 内
-100 <= Node.val <= 100

https://leetcode.cn/problems/binary-tree-zigzag-level-order-traversal/
"""

from libs.binary_tree.tree_node import TreeNode


# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right
class Solution:
    def zigzagLevelOrder(self, root: TreeNode | None) -> list[list[int]]:
        if not root:
            return []

        nodes = [root]
        res = []
        left_to_right = True
        while nodes:
            vals = []
            next_nodes = []
            for node in nodes:
                vals.append(node.val)
                if node.left:
                    next_nodes.append(node.left)
                if node.right:
                    next_nodes.append(node.right)
            if not left_to_right:
                vals.reverse()
            res.append(vals)
            nodes = next_nodes
            left_to_right ^= True
        return res


if __name__ == "__main__":
    from collections import deque

    cases: list[list[int | None]] = [
        [3, 9, 20, None, None, 15, 7],  # [[3],[20,9],[15,7]]
        [1],  # [[1]]
        [],  # []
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
        print(Solution().zigzagLevelOrder(root))
