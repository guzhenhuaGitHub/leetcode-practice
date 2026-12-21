"""
236. 二叉树的最近公共祖先
难度：中等

给定一个二叉树, 找到该树中两个指定节点的最近公共祖先。

百度百科中最近公共祖先的定义为：“对于有根树 T 的两个节点 p、q，最近公共祖先表示为一个节点 x，满足 x 是 p、q 的祖先且 x 的深度尽可能大（一个节点也可以是它自己的祖先）。”

示例 1：
https://assets.leetcode.com/uploads/2018/12/14/binarytree.png
输入：root = [3,5,1,6,2,0,8,null,null,7,4], p = 5, q = 1
输出：3
解释：节点 5 和节点 1 的最近公共祖先是节点 3 。

示例 2：
https://assets.leetcode.com/uploads/2018/12/14/binarytree.png
输入：root = [3,5,1,6,2,0,8,null,null,7,4], p = 5, q = 4
输出：5
解释：节点 5 和节点 4 的最近公共祖先是节点 5 。因为根据定义最近公共祖先节点可以为节点本身。

示例 3：
输入：root = [1,2], p = 1, q = 2
输出：1

提示：
- 树中节点数目在范围 [2, 10^5] 内。
- -10^9 <= Node.val <= 10^9
- 所有 Node.val 互不相同 。
- p != q
- p 和 q 均存在于给定的二叉树中。

https://leetcode.cn/problems/lowest-common-ancestor-of-a-binary-tree/
"""

from enum import Enum, auto

from libs.binary_tree.tree_node import TreeNode


class Event(Enum):
    ENTER, LEAVE = auto(), auto()


# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, x):
#         self.val = x
#         self.left = None
#         self.right = None
class Solution:
    def lowestCommonAncestor(self, root: TreeNode, p: TreeNode, q: TreeNode) -> TreeNode:
        stack: list[tuple[Event, TreeNode]] = [(Event.ENTER, root)]
        nodes: list[TreeNode] = []
        path_p: list[TreeNode] = []
        path_q: list[TreeNode] = []
        while stack:
            event, node = stack.pop()
            match event:
                case Event.ENTER:
                    stack.append((Event.LEAVE, node))
                    nodes.append(node)
                    if node is p:
                        path_p = nodes.copy()
                    elif node is q:
                        path_q = nodes.copy()
                    if path_p and path_q:
                        break
                    if node.left:
                        stack.append((Event.ENTER, node.left))
                    if node.right:
                        stack.append((Event.ENTER, node.right))
                case Event.LEAVE:
                    nodes.pop()

        return path_p[
            max(i for i in range(min(len(path_p), len(path_q))) if path_p[i] is path_q[i])
        ]


if __name__ == "__main__":
    from collections import deque

    cases: list[tuple[list[int | None], int, int]] = [
        ([3, 5, 1, 6, 2, 0, 8, None, None, 7, 4], 5, 1),  # 3
        ([3, 5, 1, 6, 2, 0, 8, None, None, 7, 4], 5, 4),  # 5
        ([1, 2], 1, 2),  # 1
    ]
    for values, p, q in cases:
        assert values[0] is not None
        root = TreeNode(values[0])
        nodes = {root.val: root}
        queue = deque([root])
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
                    nodes[value] = child
                    queue.append(child)
        result = Solution().lowestCommonAncestor(root, nodes[p], nodes[q])
        print(result.val if result is not None else None)
