"""
129. 求根节点到叶节点数字之和
难度：中等

给你一个二叉树的根节点 root ，树中每个节点都存放有一个 0 到 9 之间的数字。

每条从根节点到叶节点的路径都代表一个数字：
例如，从根节点到叶节点的路径 1 -> 2 -> 3 表示数字 123 。

计算从根节点到叶节点生成的所有数字之和。

叶节点是指没有子节点的节点。

示例 1：
https://assets.leetcode.com/uploads/2021/02/19/num1tree.jpg
输入：root = [1,2,3]
输出：25
解释：
从根到叶子节点路径 1->2 代表数字 12
从根到叶子节点路径 1->3 代表数字 13
因此，数字总和 = 12 + 13 = 25

示例 2：
https://assets.leetcode.com/uploads/2021/02/19/num2tree.jpg
输入：root = [4,9,0,5,1]
输出：1026
解释：
从根到叶子节点路径 4->9->5 代表数字 495
从根到叶子节点路径 4->9->1 代表数字 491
从根到叶子节点路径 4->0 代表数字 40
因此，数字总和 = 495 + 491 + 40 = 1026

提示：
树中节点的数目在范围 [1, 1000] 内
0 <= Node.val <= 9
树的深度不超过 10

https://leetcode.cn/problems/sum-root-to-leaf-numbers/
"""

from libs.binary_tree.tree_node import TreeNode


# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right
class Solution:
    def sumNumbers(self, root: TreeNode | None) -> int:
        if not root:
            return 0
        self.sum = 0
        self._travesal(root, 0)
        return self.sum

    def _travesal(self, node: TreeNode, sum: int):
        sum = sum * 10 + node.val
        if not node.left and not node.right:
            self.sum += sum

        if node.left:
            self._travesal(node.left, sum)
        if node.right:
            self._travesal(node.right, sum)


if __name__ == "__main__":
    from collections import deque

    cases: list[list[int | None]] = [
        [1, 2, 3],  # 25
        [4, 9, 0, 5, 1],  # 1026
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
        print(Solution().sumNumbers(root))
