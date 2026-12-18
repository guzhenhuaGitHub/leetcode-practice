"""
113. 路径总和 II
难度：中等

给你二叉树的根节点 root 和一个整数目标和 targetSum ，找出所有从根节点到叶子节点路径总和等于给定目标和的路径。

叶子节点是指没有子节点的节点。

示例 1：
https://assets.leetcode.com/uploads/2021/01/18/pathsumii1.jpg
输入：root = [5,4,8,11,null,13,4,7,2,null,null,5,1], targetSum = 22
输出：[[5,4,11,2],[5,8,4,5]]

示例 2：
https://assets.leetcode.com/uploads/2021/01/18/pathsum2.jpg
输入：root = [1,2,3], targetSum = 5
输出：[]

示例 3：
输入：root = [1,2], targetSum = 0
输出：[]

提示：
树中节点总数在范围 [0, 5000] 内
-1000 <= Node.val <= 1000
-1000 <= targetSum <= 1000

https://leetcode.cn/problems/path-sum-ii/
"""

from enum import Enum, auto

from libs.binary_tree.tree_node import TreeNode


# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right
class Solution:
    class Event(Enum):
        ENTER, LEAVE = auto(), auto()

    def pathSum(self, root: TreeNode | None, targetSum: int) -> list[list[int]]:
        node = root
        if not node:
            return []

        path, path_sum = [], 0
        events = [(node, Solution.Event.ENTER)]
        res = []

        while events:
            node, event = events.pop()

            match event:
                case Solution.Event.ENTER:
                    events.append((node, Solution.Event.LEAVE))
                    path.append(node.val)
                    path_sum += node.val
                    if not node.left and not node.right:
                        if path_sum == targetSum:
                            res.append(path.copy())
                        continue
                    if node.right:
                        events.append((node.right, Solution.Event.ENTER))
                    if node.left:
                        events.append((node.left, Solution.Event.ENTER))
                case Solution.Event.LEAVE:
                    path.pop()
                    path_sum -= node.val

        return res


if __name__ == "__main__":
    from collections import deque

    cases: list[tuple[list[int | None], int]] = [
        ([5, 4, 8, 11, None, 13, 4, 7, 2, None, None, 5, 1], 22),  # [[5,4,11,2],[5,8,4,5]]
        ([1, 2, 3], 5),  # []
        ([1, 2], 0),  # []
        ([1, 2], 1),  # []
        ([0, 0, 0], 0),  # [[0,0],[0,0]]
    ]
    for values, target in cases:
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
        print(Solution().pathSum(root, target))
