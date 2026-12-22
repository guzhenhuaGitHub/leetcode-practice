# 解题计划

专题分类及专题完成状态见 [专题分类](categories.md)；练习顺序、题目完成状态和 Plus 标记维护在本文件，不在 `AGENTS.md` 或 `README.md` 重复记录题单。

- 每个专题使用二级标题；专题内用有序列表组织阶段，阶段下用无序 checkbox 列表列出题目，不使用三级标题，按列表顺序练习。
- `[x]`：已完成，有本人确认、LeetCode 提交通过或该题相关测试通过的记录。仅创建题面、模板或测试不算完成；勾选不保证仓库已有对应实现。
- `[ ]`：未完成；标注“完成状态待核对”的题目尚不能确认是否做完。
- 🔒：LeetCode Plus 题，默认跳过，保留未勾选；只有明确决定练习时才纳入。
- 选择下一题时，按当前专题顺序跳过已完成和 🔒 题，直接使用计划记录，不重新查询本人账号；旧记录中的“完成状态待核对”不阻断创建练习档案，也不视为账号未通过。
- 新开专题时，在本文件追加二级专题标题、阶段有序列表及嵌套的无序 checkbox 题单；完成一道题后更新对应勾选和下一题提示。

## Trie（字典树）

当前专题非 Plus 题已全部完成；1804 为 Plus，默认跳过。

1. **基础结构**：掌握插入、精确／前缀查询、终止标记、通配搜索及计数删除。
   - [x] [208. 实现 Trie (前缀树)](https://leetcode.cn/problems/implement-trie-prefix-tree/)
   - [x] [211. 添加与搜索单词 - 数据结构设计](https://leetcode.cn/problems/design-add-and-search-words-data-structure/)
   - [ ] 🔒 [1804. 实现 Trie （前缀树） II](https://leetcode.cn/problems/implement-trie-ii-prefix-tree/) — Plus，默认跳过
2. **前缀应用**：练习最短词根、前缀聚合与路径条件。
   - [x] [648. 单词替换](https://leetcode.cn/problems/replace-words/)
   - [x] [677. 键值映射](https://leetcode.cn/problems/map-sum-pairs/)
   - [x] [720. 词典中最长的单词](https://leetcode.cn/problems/longest-word-in-dictionary/)
   - [x] [2416. 字符串的前缀分数和](https://leetcode.cn/problems/sum-of-prefix-scores-of-strings/)
3. **组合查询与编码**：练习候选排序、前后缀索引及反向 Trie；对比排序数组等替代方案，不强制每题使用 Trie。
   - [x] [1268. 搜索推荐系统](https://leetcode.cn/problems/search-suggestions-system/)
   - [x] [745. 前缀和后缀搜索](https://leetcode.cn/problems/prefix-and-suffix-search/)
   - [x] [820. 单词的压缩编码](https://leetcode.cn/problems/short-encoding-of-words/)
4. **进阶搜索与结构**：练习 Trie 与回溯、流式后缀查询、子树结构判重的结合。
   - [x] [212. 单词搜索 II](https://leetcode.cn/problems/word-search-ii/)
   - [x] [1032. 字符流](https://leetcode.cn/problems/stream-of-characters/)
   - [x] [1948. 删除系统中的重复文件夹](https://leetcode.cn/problems/delete-duplicate-folders-in-system/)

完成状态与 Plus 标记已按 leetcode.cn 本人账号的通过记录及官方题目资料核对（2026-12-02）；上述 13 题中仅 1804 为 Plus。

212、1032 已由本人确认通过（2026-12-03）。
1948 已由本人确认通过（2026-12-04）。

## 线段树

当前专题非 Plus 题已全部完成。307、699 已由本人确认通过（2026-12-04）；715、732 已由本人确认通过（2026-12-07）；2569、2407 已由本人确认通过（2026-12-08）。下一专题：[单调栈](#单调栈)。

1. **基础结构与单点修改**：掌握递归建树、区间合并、单点修改和区间查询；对比树状数组的适用范围。
   - [x] [307. 区域和检索 - 数组可修改](https://leetcode.cn/problems/range-sum-query-mutable/)
2. **区间更新与懒标记**：练习区间赋值、区间最大值，以及离散化后的区间映射。
   - [x] [699. 掉落的方块](https://leetcode.cn/problems/falling-squares/)
3. **稀疏区间与动态开点**：处理大坐标范围，按需创建节点；练习区间覆盖、移除和区间加法，区分半开区间与闭区间。
   - [x] [715. Range 模块](https://leetcode.cn/problems/range-module/)
   - [x] [732. 我的日程安排表 III](https://leetcode.cn/problems/my-calendar-iii/) — 本人确认通过（2026-12-07），非 Plus
4. **状态合并与应用**：练习区间翻转标记的组合，以及用值域区间查询加速动态规划。
   - [x] [2569. 更新数组后处理求和查询](https://leetcode.cn/problems/handling-sum-queries-after-update/) — 本人确认通过（2026-12-08），非 Plus
   - [x] [2407. 最长递增子序列 II](https://leetcode.cn/problems/longest-increasing-subsequence-ii/) — 本人确认通过（2026-12-08），非 Plus

本专题只维护练习计划，不提前创建题目档案；不强制每题使用同一种线段树表示，也可对比有序区间、差分等替代方案。

## 单调栈

当前专题非 Plus 题已全部完成。739、84、85、907 已由本人确认通过（2026-12-08）；2104、1856 已由本人确认通过（2026-12-09）。下一专题：[滑动窗口](#滑动窗口)。

1. **基础找边界**：掌握下一个更大元素、下标栈与循环数组，区分严格与非严格比较。
   - [x] [496. 下一个更大元素 I](https://leetcode.cn/problems/next-greater-element-i/)
   - [x] [503. 下一个更大元素 II](https://leetcode.cn/problems/next-greater-element-ii/)
   - [x] [739. 每日温度](https://leetcode.cn/problems/daily-temperatures/)
2. **面积与积水**：利用左右边界计算宽度，处理等高柱子；将矩阵转为柱状图。
   - [x] [84. 柱状图中最大的矩形](https://leetcode.cn/problems/largest-rectangle-in-histogram/)
   - [x] [85. 最大矩形](https://leetcode.cn/problems/maximal-rectangle/)
   - [x] [42. 接雨水](https://leetcode.cn/problems/trapping-rain-water/)
3. **子数组贡献计数**：用左右边界分配子数组，避免重复值重复计数；结合前缀和。
   - [x] [907. 子数组的最小值之和](https://leetcode.cn/problems/sum-of-subarray-minimums/)
   - [x] [2104. 子数组范围和](https://leetcode.cn/problems/sum-of-subarray-ranges/)
   - [x] [1856. 子数组最小乘积的最大值](https://leetcode.cn/problems/maximum-subarray-min-product/)

上述 9 题已核对 leetcode.cn 本人账号状态与 Plus 属性（2026-12-08）：496、503、42 已通过，其余尚未通过；全部非 Plus。账号通过不代表仓库已有实现或本地测试通过。

## 滑动窗口

当前专题非 Plus 题已全部完成。1456、209、1004、76、239 已由本人确认通过（2026-12-09）；862 已由本人确认通过（2026-12-10）。下一专题：[二分查找](#二分查找)。

1. **定长窗口**：维护窗口内统计量，理解移入与移出。
   - [x] [643. 子数组最大平均数 I](https://leetcode.cn/problems/maximum-average-subarray-i/)
   - [x] [1456. 定长子串中元音的最大数目](https://leetcode.cn/problems/maximum-number-of-vowels-in-a-substring-of-given-length/)
2. **变长窗口**：维护合法窗口，区分求最长与求最短的收缩条件。
   - [x] [209. 长度最小的子数组](https://leetcode.cn/problems/minimum-size-subarray-sum/)
   - [x] [3. 无重复字符的最长子串](https://leetcode.cn/problems/longest-substring-without-repeating-characters/)
   - [x] [1004. 最大连续1的个数 III](https://leetcode.cn/problems/max-consecutive-ones-iii/)
   - [x] [904. 水果成篮](https://leetcode.cn/problems/fruit-into-baskets/)
3. **频次与覆盖**：维护字符计数，区分精确匹配与覆盖要求。
   - [x] [567. 字符串的排列](https://leetcode.cn/problems/permutation-in-string/)
   - [x] [438. 找到字符串中所有字母异位词](https://leetcode.cn/problems/find-all-anagrams-in-a-string/)
   - [x] [76. 最小覆盖子串](https://leetcode.cn/problems/minimum-window-substring/)
4. **单调队列进阶**：维护窗口极值；结合前缀和处理含负数的最短区间。
   - [x] [239. 滑动窗口最大值](https://leetcode.cn/problems/sliding-window-maximum/)
   - [x] [862. 和至少为 K 的最短子数组](https://leetcode.cn/problems/shortest-subarray-with-sum-at-least-k/)

上述 11 题已核对 leetcode.cn 本人账号状态与 Plus 属性（2026-12-09）：643、3、904、567、438 已通过，其余未通过；全部非 Plus。账号通过不代表仓库已有实现或本地测试通过。

## 二分查找

当前专题非 Plus 题已全部完成。33、1011、410 已由本人确认通过（2026-12-10）。下一专题待选择。

1. **基础与边界**：练习查找、插入位置与左右边界。
   - [x] [704. 二分查找](https://leetcode.cn/problems/binary-search/)
   - [x] [35. 搜索插入位置](https://leetcode.cn/problems/search-insert-position/)
   - [x] [34. 在排序数组中查找元素的第一个和最后一个位置](https://leetcode.cn/problems/find-first-and-last-position-of-element-in-sorted-array/)
2. **局部单调性**：处理旋转数组与峰值。
   - [x] [33. 搜索旋转排序数组](https://leetcode.cn/problems/search-in-rotated-sorted-array/)
   - [x] [153. 寻找旋转排序数组中的最小值](https://leetcode.cn/problems/find-minimum-in-rotated-sorted-array/)
   - [x] [162. 寻找峰值](https://leetcode.cn/problems/find-peak-element/)
3. **答案二分**：把最优值转为单调的可行性判断。
   - [x] [875. 爱吃香蕉的珂珂](https://leetcode.cn/problems/koko-eating-bananas/)
   - [x] [1011. 在 D 天内送达包裹的能力](https://leetcode.cn/problems/capacity-to-ship-packages-within-d-days/)
   - [x] [410. 分割数组的最大值](https://leetcode.cn/problems/split-array-largest-sum/)

上述 9 题已核对 leetcode.cn 本人账号状态与 Plus 属性（2026-12-10）：704、35、34、153、162、875 已通过；33、1011、410 未通过；全部非 Plus。账号通过不代表仓库已有实现或本地测试通过。

## 堆（优先队列）

当前专题非 Plus 题已全部完成；502 已由本人确认通过（2026-12-14）。下一专题：贪心。

1. **基础与 Top K**：维护极值，理解堆大小与候选淘汰。
   - [x] [1046. 最后一块石头的重量](https://leetcode.cn/problems/last-stone-weight/)
   - [x] [215. 数组中的第K个最大元素](https://leetcode.cn/problems/kth-largest-element-in-an-array/)
   - [x] [347. 前 K 个高频元素](https://leetcode.cn/problems/top-k-frequent-elements/)
   - [x] [703. 数据流中的第 K 大元素](https://leetcode.cn/problems/kth-largest-element-in-a-stream/)
2. **多路合并**：维护每路候选，按顺序扩展。
   - [x] [373. 查找和最小的 K 对数字](https://leetcode.cn/problems/find-k-pairs-with-smallest-sums/)
   - [x] [23. 合并 K 个升序链表](https://leetcode.cn/problems/merge-k-sorted-lists/)
   - [x] [632. 最小区间](https://leetcode.cn/problems/smallest-range-covering-elements-from-k-lists/)
3. **双堆与动态候选**：维护中位数与可选项目。
   - [x] [295. 数据流的中位数](https://leetcode.cn/problems/find-median-from-data-stream/)
   - [x] [502. IPO](https://leetcode.cn/problems/ipo/)

上述 9 题已核对 leetcode.cn 本人账号状态与 Plus 属性（2026-12-10）：215、347、23、632 已通过，其余未通过；全部非 Plus。账号通过不代表仓库已有实现或本地测试通过。

## 贪心

当前专题非 Plus 题已全部完成；630 已提交通过（2026-12-15）。下一专题：动态规划。

1. **局部选择与正确性**：练习候选替换、数字调整与全局约束。
   - [x] [376. 摆动序列](https://leetcode.cn/problems/wiggle-subsequence/)
   - [x] [738. 单调递增的数字](https://leetcode.cn/problems/monotone-increasing-digits/)
   - [x] [134. 加油站](https://leetcode.cn/problems/gas-station/)
   - [x] [135. 分发糖果](https://leetcode.cn/problems/candy/)
2. **区间选择与覆盖**：练习区间取舍与覆盖范围扩展。
   - [x] [435. 无重叠区间](https://leetcode.cn/problems/non-overlapping-intervals/)
   - [x] [1024. 视频拼接](https://leetcode.cn/problems/video-stitching/)
3. **调度与候选替换**：结合频次、堆与资源约束选择项目。
   - [x] [621. 任务调度器](https://leetcode.cn/problems/task-scheduler/)
   - [x] [871. 最低加油次数](https://leetcode.cn/problems/minimum-number-of-refueling-stops/)
   - [x] [630. 课程表 III](https://leetcode.cn/problems/course-schedule-iii/)

2026-12-14 制定计划时已批量核对本人账号：上述 9 题均未 AC（`status = null`），全部非 Plus；已 AC 的候选题未纳入计划。

## 动态规划

当前专题非 Plus 题已全部完成；97 已提交通过（2026-12-16）。下一专题：回溯。

1. **线性状态与计数**：练习环形约束、组合计数与序列分割。
   - [x] [213. 打家劫舍 II](https://leetcode.cn/problems/house-robber-ii/)
   - [x] [518. 零钱兑换 II](https://leetcode.cn/problems/coin-change-ii/)
   - [x] [139. 单词拆分](https://leetcode.cn/problems/word-break/)
2. **路径与子序列**：练习二维状态与最优方案计数。
   - [x] [931. 下降路径最小和](https://leetcode.cn/problems/minimum-falling-path-sum/)
   - [x] [673. 最长递增子序列的个数](https://leetcode.cn/problems/number-of-longest-increasing-subsequence/)
   - [x] [1143. 最长公共子序列](https://leetcode.cn/problems/longest-common-subsequence/)
3. **字符串状态转移**：练习编辑操作与交错匹配。
   - [x] [72. 编辑距离](https://leetcode.cn/problems/edit-distance/)
   - [x] [97. 交错字符串](https://leetcode.cn/problems/interleaving-string/)

2026-12-15 已批量核对 25 道候选题的本人账号状态及 Plus 属性；以上 8 题均未 AC（`status = null`）、非 Plus，其余已 AC 候选未纳入。

## 回溯

本专题全部非 Plus 题已完成（2026-12-18）。

1. **选择与剪枝**：练习子集选择、候选冲突与分支枚举。
   - [x] [1239. 串联字符串的最大长度](https://leetcode.cn/problems/maximum-length-of-a-concatenated-string-with-unique-characters/)
   - [x] [784. 字母大小写全排列](https://leetcode.cn/problems/letter-case-permutation/)
   - [x] [2597. 美丽子集的数目](https://leetcode.cn/problems/the-number-of-beautiful-subsets/)
2. **切分与分配**：练习唯一性约束、对称剪枝与最优方案。
   - [x] [1593. 拆分字符串使唯一子字符串的数目最大](https://leetcode.cn/problems/split-a-string-into-the-max-number-of-unique-substrings/)
   - [x] [473. 火柴拼正方形](https://leetcode.cn/problems/matchsticks-to-square/)
   - [x] [698. 划分为k个相等的子集](https://leetcode.cn/problems/partition-to-k-equal-sum-subsets/)
   - [x] [2305. 公平分发饼干](https://leetcode.cn/problems/fair-distribution-of-cookies/)
3. **约束搜索**：练习候选排除与状态恢复。
   - [x] [37. 解数独](https://leetcode.cn/problems/sudoku-solver/)

2026-12-16 已查询 26 道候选题；以上 8 题均确认未 AC（`status = null`）、非 Plus。17 道已 AC 候选排除；另一个候选查询结果为空，未纳入。

## 二叉树

本专题全部非 Plus 题已完成（2026-12-22）。下一专题：[图](#图)。

1. **递归与子树信息**：练习路径回溯、沿途状态传递与子树结果合并。
   - [x] [113. 路径总和 II](https://leetcode.cn/problems/path-sum-ii/)
   - [x] [129. 求根节点到叶节点数字之和](https://leetcode.cn/problems/sum-root-to-leaf-numbers/)
   - [x] [687. 最长同值路径](https://leetcode.cn/problems/longest-univalue-path/)
2. **层序遍历**：练习逐层处理、遍历顺序与完全二叉树判定。
   - [x] [199. 二叉树的右视图](https://leetcode.cn/problems/binary-tree-right-side-view/)
   - [x] [103. 二叉树的锯齿形层序遍历](https://leetcode.cn/problems/binary-tree-zigzag-level-order-traversal/)
   - [x] [958. 二叉树的完全性检验](https://leetcode.cn/problems/check-completeness-of-a-binary-tree/)
3. **二叉搜索树与综合递归**：练习有序性、结构修改、公共祖先与跨子树路径；124 为困难题，最后练习。
   - [x] [98. 验证二叉搜索树](https://leetcode.cn/problems/validate-binary-search-tree/)
   - [x] [450. 删除二叉搜索树中的节点](https://leetcode.cn/problems/delete-node-in-a-bst/)
   - [x] [236. 二叉树的最近公共祖先](https://leetcode.cn/problems/lowest-common-ancestor-of-a-binary-tree/)
   - [x] [124. 二叉树中的最大路径和](https://leetcode.cn/problems/binary-tree-maximum-path-sum/)

2026-12-18 已批量核对 40 道候选题的本人账号状态与 Plus 属性；28 道已 AC 候选排除。以上 10 题均确认未 AC（`status = null`）、非 Plus。

## 图

当前专题：图。下一题：841. 钥匙和房间，非 Plus。

1. **基础遍历与建图**：从房间可达性扩展到图克隆、网格连通分量，维护访问状态。
   - [ ] [841. 钥匙和房间](https://leetcode.cn/problems/keys-and-rooms/)
   - [ ] [133. 克隆图](https://leetcode.cn/problems/clone-graph/)
   - [ ] [200. 岛屿数量](https://leetcode.cn/problems/number-of-islands/)
2. **最短步数与多源搜索**：练习分层遍历、多起点传播及带颜色约束的状态。
   - [ ] [994. 腐烂的橘子](https://leetcode.cn/problems/rotting-oranges/)
   - [ ] [542. 01 矩阵](https://leetcode.cn/problems/01-matrix/)
   - [ ] [1129. 颜色交替的最短路径](https://leetcode.cn/problems/shortest-path-with-alternating-colors/)
3. **着色与有向环**：区分已访问和当前搜索路径，判断二分图与最终安全状态。
   - [ ] [785. 判断二分图](https://leetcode.cn/problems/is-graph-bipartite/)
   - [ ] [802. 找到最终的安全状态](https://leetcode.cn/problems/find-eventual-safe-states/)
4. **拓扑排序与依赖传播**：练习入度、合法顺序及有向无环图中的祖先关系。
   - [ ] [210. 课程表 II](https://leetcode.cn/problems/course-schedule-ii/)
   - [ ] [2192. 有向无环图中一个节点的所有祖先](https://leetcode.cn/problems/all-ancestors-of-a-node-in-a-directed-acyclic-graph/)
5. **进阶环与桥**：处理单出边有向图中的最长环，以及无向网络中的关键连接。
   - [ ] [2360. 图中的最长环](https://leetcode.cn/problems/longest-cycle-in-a-graph/)
   - [ ] [1192. 查找集群内的关键连接](https://leetcode.cn/problems/critical-connections-in-a-network/)

2026-12-22 已批量核对 40 道候选题的本人账号状态与 Plus 属性；8 道已 AC 候选排除。以上 12 题均确认未 AC（`status = null`）、非 Plus。
