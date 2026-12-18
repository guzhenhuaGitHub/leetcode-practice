"""
199. 二叉树的右视图
难度：中等

给定一个二叉树的 根节点 root，想象自己站在它的右侧，按照从顶部到底部的顺序，返回从右侧所能看到的节点值。

示例 1：
输入：root = [1,2,3,null,5,null,4]
输出：[1,3,4]
解释：
https://assets.leetcode.com/uploads/2024/11/24/tmpd5jn43fs-1.png

示例 2：
输入：root = [1,2,3,4,null,null,null,5]
输出：[1,3,4,5]
解释：
https://assets.leetcode.com/uploads/2024/11/24/tmpkpe40xeh-1.png

示例 3：
输入：root = [1,null,3]
输出：[1,3]

示例 4：
输入：root = []
输出：[]

提示:
二叉树的节点个数的范围是 [0,100]
-100 <= Node.val <= 100

https://leetcode.cn/problems/binary-tree-right-side-view/
"""

from libs.binary_tree.tree_node import TreeNode


# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right
class Solution:
    def rightSideView(self, root: TreeNode | None) -> list[int]:
        self._views: list[int] = []
        if root:
            self.dfs(root, 0)
        return self._views

    def dfs(self, node: TreeNode, depth: int):
        if len(self._views) <= depth:
            self._views.append(node.val)
        if node.right:
            self.dfs(node.right, depth + 1)
        if node.left:
            self.dfs(node.left, depth + 1)


if __name__ == "__main__":
    from collections import deque

    cases: list[list[int | None]] = [
        [1, 2, 3, None, 5, None, 4],  # [1,3,4]
        [1, 2, 3, 4, None, None, None, 5],  # [1,3,4,5]
        [1, None, 3],  # [1,3]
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
        print(Solution().rightSideView(root))
