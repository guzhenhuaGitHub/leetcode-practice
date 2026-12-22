"""
133. 克隆图
难度：中等

给你无向 连通 图中一个节点的引用，请你返回该图的 深拷贝（克隆）。

图中的每个节点都包含它的值 val（int）和其邻居的列表（list[Node]）。

class Node {
    public int val;
    public List<Node> neighbors;
}

测试用例格式：

简单起见，每个节点的值都和它的索引相同。例如，第一个节点值为 1（val = 1），第二个节点值为 2（val = 2），以此类推。该图在测试用例中使用邻接列表表示。

邻接列表 是用于表示有限图的无序列表的集合。每个列表都描述了图中节点的邻居集。

给定节点将始终是图中的第一个节点（值为 1）。你必须将 给定节点的拷贝 作为对克隆图的引用返回。

示例 1：
https://assets.leetcode.cn/aliyun-lc-upload/uploads/2020/02/01/133_clone_graph_question.png
输入：adjList = [[2,4],[1,3],[2,4],[1,3]]
输出：[[2,4],[1,3],[2,4],[1,3]]
解释：
图中有 4 个节点。
节点 1 的值是 1，它有两个邻居：节点 2 和 4 。
节点 2 的值是 2，它有两个邻居：节点 1 和 3 。
节点 3 的值是 3，它有两个邻居：节点 2 和 4 。
节点 4 的值是 4，它有两个邻居：节点 1 和 3 。

示例 2：
https://assets.leetcode.cn/aliyun-lc-upload/uploads/2020/02/01/graph.png
输入：adjList = [[]]
输出：[[]]
解释：输入包含一个空列表。该图仅仅只有一个值为 1 的节点，它没有任何邻居。

示例 3：
输入：adjList = []
输出：[]

提示：
- 这张图中的节点数在 [0, 100] 之间。
- 1 <= Node.val <= 100
- 每个节点值 Node.val 都是唯一的，
- 图中没有重复的边，也没有自环。
- 图是连通图，你可以从给定节点访问到所有节点。

https://leetcode.cn/problems/clone-graph/
"""

from libs.graph.node import Node

"""
# Definition for a Node.
class Node:
    def __init__(self, val = 0, neighbors = None):
        self.val = val
        self.neighbors = neighbors if neighbors is not None else []
"""


class Solution:
    def cloneGraph(self, node: Node | None) -> Node | None:
        if not node:
            return None

        nodes: dict[int, Node] = {}
        stack = [node]
        flags: list[bool] = [False] * 101

        while stack:
            _node = stack.pop()
            if flags[_node.val]:
                continue

            flags[_node.val] = True

            if _node.val not in nodes:
                nodes[_node.val] = Node(_node.val, [])

            for neighbor in _node.neighbors:
                if neighbor.val not in nodes:
                    nodes[neighbor.val] = Node(neighbor.val, [])
                nodes[_node.val].neighbors.append(nodes[neighbor.val])

                if not flags[neighbor.val]:
                    stack.append(neighbor)

        return nodes[node.val]


if __name__ == "__main__":
    cases: list[list[list[int]]] = [
        [[2, 4], [1, 3], [2, 4], [1, 3]],  # [[2,4],[1,3],[2,4],[1,3]]
        [[]],  # [[]]
        [],  # []
    ]
    for adjacent in cases:
        nodes = [Node(value + 1) for value in range(len(adjacent))]
        for index, neighbors in enumerate(adjacent):
            nodes[index].neighbors = [nodes[value - 1] for value in neighbors]
        result = Solution().cloneGraph(nodes[0] if nodes else None)
        if result is None:
            print([])
            continue
        visited: dict[int, list[int]] = {}
        pending = [result]
        while pending:
            current = pending.pop()
            if current.val not in visited:
                visited[current.val] = [neighbor.val for neighbor in current.neighbors]
                pending.extend(current.neighbors)
        print([visited[value] for value in sorted(visited)])
