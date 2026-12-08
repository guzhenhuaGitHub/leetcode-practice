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

当前专题非 Plus 题已全部完成。307、699 已由本人确认通过（2026-12-04）；715、732 已由本人确认通过（2026-12-07）；2569、2407 已由本人确认通过（2026-12-08）。下一专题从 [专题分类](categories.md) 选择。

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
