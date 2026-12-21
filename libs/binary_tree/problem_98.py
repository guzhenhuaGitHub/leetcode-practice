"""
98. 验证二叉搜索树
难度：中等

给你一个二叉树的根节点 root ，判断其是否是一个有效的二叉搜索树。

有效 二叉搜索树定义如下：
- 节点的左子树只包含 严格小于 当前节点的数。
- 节点的右子树只包含 严格大于 当前节点的数。
- 所有左子树和右子树自身必须也是二叉搜索树。

示例 1：
https://assets.leetcode.com/uploads/2020/12/01/tree1.jpg
输入：root = [2,1,3]
输出：true

示例 2：
https://assets.leetcode.com/uploads/2020/12/01/tree2.jpg
输入：root = [5,1,4,null,null,3,6]
输出：false
解释：根节点的值是 5 ，但是右子节点的值是 4 。

提示：
树中节点数目范围在 [1, 10^4] 内
-2^31 <= Node.val <= 2^31 - 1

https://leetcode.cn/problems/validate-binary-search-tree/
"""

from collections import deque

from libs.binary_tree.tree_node import TreeNode


# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right
class Solution:
    def isValidBST(self, root: TreeNode | None) -> bool:
        if not root:
            return False

        queue: deque[tuple[TreeNode, int, int]] = deque()
        queue.append((root, -(2**31), 2**31 - 1))
        while queue:
            node, min, max = queue.popleft()
            if not (min <= node.val <= max):
                return False

            if node.left:
                queue.append((node.left, min, node.val - 1))
            if node.right:
                queue.append((node.right, node.val + 1, max))
        return True


if __name__ == "__main__":
    cases: list[list[int | None]] = [
        [2, 1, 3],  # True
        [5, 1, 4, None, None, 3, 6],  # False
        [5, 2, 8, None, 6],  # False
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
        print(Solution().isValidBST(root))
