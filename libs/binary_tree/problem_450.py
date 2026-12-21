"""
450. 删除二叉搜索树中的节点
难度：中等

给定一个二叉搜索树的根节点 root 和一个值 key，删除二叉搜索树中的 key 对应的节点，并保证二叉搜索树的性质不变。返回二叉搜索树（有可能被更新）的根节点的引用。

一般来说，删除节点可分为两个步骤：
1. 首先找到需要删除的节点；
2. 如果找到了，删除它。

示例 1:
https://assets.leetcode.com/uploads/2020/09/04/del_node_1.jpg
输入：root = [5,3,6,2,4,null,7], key = 3
输出：[5,4,6,2,null,null,7]
解释：给定需要删除的节点值是 3，所以我们首先找到 3 这个节点，然后删除它。
一个正确的答案是 [5,4,6,2,null,null,7], 如下图所示。
另一个正确答案是 [5,2,6,null,4,null,7]。
https://assets.leetcode.com/uploads/2020/09/04/del_node_supp.jpg

示例 2:
输入: root = [5,3,6,2,4,null,7], key = 0
输出: [5,3,6,2,4,null,7]
解释: 二叉树不包含值为 0 的节点

示例 3:
输入: root = [], key = 0
输出: []

提示:
- 节点数的范围 [0, 10^4].
- -10^5 <= Node.val <= 10^5
- 节点值唯一
- root 是合法的二叉搜索树
- -10^5 <= key <= 10^5

进阶：要求算法时间复杂度为 O(h)，h 为树的高度。

https://leetcode.cn/problems/delete-node-in-a-bst/
"""

from libs.binary_tree.tree_node import TreeNode


# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right
class Solution:
    def deleteNode(self, root: TreeNode | None, key: int) -> TreeNode | None:
        if not root:
            return root

        parent, node, is_left = self._find_matched_node(root, key)

        if not node:
            return root

        child = self._delete_node(parent, node, is_left)
        return child if not parent else root

    def _find_matched_node(
        self, root: TreeNode, key: int
    ) -> tuple[TreeNode | None, TreeNode | None, bool]:
        parent: TreeNode | None = None
        node: TreeNode | None = root
        is_left = True
        while node:
            if node.val == key:
                break
            elif node.val < key:
                parent, node, is_left = node, node.right, False
            else:
                parent, node, is_left = node, node.left, True
        return parent, node, is_left

    def _find_min_node(self, root: TreeNode) -> tuple[TreeNode | None, TreeNode]:
        parent: TreeNode | None = None
        node: TreeNode = root
        while node.left:
            parent, node = node, node.left
        return (parent, node)

    def _delete_node(
        self, parent: TreeNode | None, node: TreeNode, is_left: bool
    ) -> TreeNode | None:
        if node.left and node.right:
            _parent, _node = self._find_min_node(node.right)
            node.val = _node.val
            if _parent is None:
                self._delete_node(node, _node, False)
            else:
                self._delete_node(_parent, _node, True)
            return node

        child = node.left or node.right
        if not parent:
            return child
        if is_left:
            parent.left = child
        else:
            parent.right = child
        return None


if __name__ == "__main__":
    from collections import deque

    cases: list[tuple[list[int | None], int]] = [
        # ([5, 3, 6, 2, 4, None, 7], 3),  # [5,4,6,2,None,None,7]
        # ([5, 3, 6, 2, 4, None, 7], 0),  # [5,3,6,2,4,None,7]
        # ([], 0),  # []
        # ([5, 3, 8, 2, 4, 6, 9, None, None, None, None, None, 7], 5),
        # ([2, 1, 3], 1),
        ([100000], 100000),
    ]
    for values, key in cases:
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
        result = Solution().deleteNode(root, key)
        output: list[int | None] = []
        pending = deque([result])
        while pending:
            node = pending.popleft()
            output.append(None if node is None else node.val)
            if node is not None:
                pending.extend((node.left, node.right))
        while output and output[-1] is None:
            output.pop()
        print(output)
