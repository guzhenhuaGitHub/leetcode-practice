# 解题计划

所有专题、练习顺序和完成状态统一维护在本文件，不在 `AGENTS.md` 或 `README.md` 重复记录题单。

- 每个专题使用二级标题；专题内按阶段和清单从上到下练习。
- `[x]`：已完成，有本人确认、LeetCode 提交通过或该题相关测试通过的记录。仅创建题面、模板或测试不算完成；勾选不保证仓库已有对应实现。
- `[ ]`：未完成；标注“完成状态待核对”的题目尚不能确认是否做完。
- 🔒：LeetCode Plus 题，默认跳过，保留未勾选；只有明确决定练习时才纳入。
- 选择下一题时，按当前专题顺序跳过已完成和 🔒 题；遇到完成状态待核对的题，先核对，不擅自当作已完成。
- 新开专题时，在本文件追加专题标题和有序的 checkbox 清单；完成一道题后更新对应勾选和下一题提示。

## Trie（字典树）

下一题：[1948. 删除系统中的重复文件夹](https://leetcode.cn/problems/delete-duplicate-folders-in-system/)。

### 1. 基础结构

掌握插入、精确／前缀查询、终止标记、通配搜索及计数删除。

- [x] [208. 实现 Trie (前缀树)](https://leetcode.cn/problems/implement-trie-prefix-tree/)
- [x] [211. 添加与搜索单词 - 数据结构设计](https://leetcode.cn/problems/design-add-and-search-words-data-structure/)
- [ ] 🔒 [1804. 实现 Trie （前缀树） II](https://leetcode.cn/problems/implement-trie-ii-prefix-tree/) — Plus，默认跳过

### 2. 前缀应用

练习最短词根、前缀聚合与路径条件。

- [x] [648. 单词替换](https://leetcode.cn/problems/replace-words/)
- [x] [677. 键值映射](https://leetcode.cn/problems/map-sum-pairs/)
- [x] [720. 词典中最长的单词](https://leetcode.cn/problems/longest-word-in-dictionary/)
- [x] [2416. 字符串的前缀分数和](https://leetcode.cn/problems/sum-of-prefix-scores-of-strings/)

### 3. 组合查询与编码

练习候选排序、前后缀索引及反向 Trie；对比排序数组等替代方案，不强制每题使用 Trie。

- [x] [1268. 搜索推荐系统](https://leetcode.cn/problems/search-suggestions-system/)
- [x] [745. 前缀和后缀搜索](https://leetcode.cn/problems/prefix-and-suffix-search/)
- [x] [820. 单词的压缩编码](https://leetcode.cn/problems/short-encoding-of-words/)

### 4. 进阶搜索与结构

练习 Trie 与回溯、流式后缀查询、子树结构判重的结合。

- [x] [212. 单词搜索 II](https://leetcode.cn/problems/word-search-ii/)
- [x] [1032. 字符流](https://leetcode.cn/problems/stream-of-characters/)
- [ ] [1948. 删除系统中的重复文件夹](https://leetcode.cn/problems/delete-duplicate-folders-in-system/)

完成状态与 Plus 标记已按 leetcode.cn 本人账号的通过记录及官方题目资料核对（2026-12-02）；上述 13 题中仅 1804 为 Plus。

212、1032 已由本人确认通过（2026-12-03）。
