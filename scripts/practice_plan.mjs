const CATEGORIES = new Map([
    ['Trie（字典树）', 'trie'], ['线段树', 'segment_tree'], ['单调栈', 'monotonic_stack'],
    ['滑动窗口', 'sliding_window'], ['二分查找', 'binary_search'], ['堆（优先队列）', 'heap'],
    ['贪心', 'greedy'], ['动态规划', 'dynamic_programming'], ['回溯', 'backtracking'],
    ['二叉树', 'binary_tree'], ['图', 'graph'],
]);
const QUESTION = /^\s*- \[([ xX])\]\s+(🔒\s*)?\[(\d+)\.\s*([^\]]+)\]\(https:\/\/leetcode\.cn\/problems\/([a-z0-9]+(?:-[a-z0-9]+)*)\/?\)/;

function parse(planText) {
    const lines = planText.split('\n');
    const topics = [];
    for (let index = 0; index < lines.length; index++) {
        const heading = lines[index].match(/^##\s+(.+?)\s*$/);
        if (heading) {
            if (topics.length) topics.at(-1).end = index;
            topics.push({ title: heading[1], start: index, end: lines.length, questions: [] });
            continue;
        }
        const topic = topics.at(-1);
        if (!topic || !/^\s*- \[[ xX]\]/.test(lines[index])) continue;
        const match = lines[index].match(QUESTION);
        if (!match) throw new Error(`题目格式无效：第 ${index + 1} 行`);
        topic.questions.push({
            id: match[3], title: match[4], slug: match[5], done: match[1].toLowerCase() === 'x',
            locked: Boolean(match[2]), line: index,
        });
    }
    if (!topics.length) throw new Error('无可提交题目：计划没有专题');
    return { lines, topics };
}

function activeTopic(plan) {
    const current = plan.topics.filter(topic => plan.lines.slice(topic.start + 1, topic.end)
        .some(line => /^当前专题[：:]/.test(line)));
    if (current.length > 1) throw new Error('当前专题不唯一');
    return current[0] ?? plan.topics.at(-1);
}

function target(topic, question) {
    const category = CATEGORIES.get(topic.title);
    if (!category) throw new Error(`专题目录未配置：${topic.title}`);
    return {
        topic: topic.title, category, id: question.id, title: question.title, slug: question.slug,
        sourcePath: `libs/${category}/problem_${question.id}.py`,
        testPath: `tests/${category}/test_${question.id}.py`,
    };
}

function requested(plan, argument) {
    if (typeof argument !== 'string' || !/^[1-9]\d*$/.test(argument.trim())) {
        throw new Error('参数必须为一个正整数题号');
    }
    const matches = plan.topics.flatMap(topic => topic.questions
        .filter(question => question.id === argument.trim()).map(question => ({ topic, question })));
    if (matches.length !== 1) throw new Error(matches.length ? '目标题目不唯一' : '目标题目不在计划中');
    return matches[0];
}

// 只定位，不读取账号、不修改文件；显式题号允许重新提交已完成题或练习 Plus 题。
export function resolvePracticeTarget(planText, argument = '') {
    const plan = parse(planText);
    if (typeof argument !== 'string') throw new Error('参数必须为一个正整数题号');
    if (argument.trim()) {
        const { topic, question } = requested(plan, argument);
        return target(topic, question);
    }
    const topic = activeTopic(plan);
    if (!topic.questions.length) throw new Error('无可提交题目：当前专题没有题目');
    const question = topic.questions.find(item => !item.done && !item.locked);
    if (!question) return null;
    const resolved = requested(plan, question.id);
    return target(resolved.topic, resolved.question);
}

// 当前专题没有可练习题时，继续查找其后已规划的专题；不回退到更早的专题。
export function getNextPracticeTarget(planText) {
    const plan = parse(planText);
    const current = activeTopic(plan);
    for (const topic of plan.topics.slice(plan.topics.indexOf(current))) {
        const question = topic.questions.find(item => !item.done && !item.locked);
        if (question) {
            const resolved = requested(plan, question.id);
            return target(resolved.topic, resolved.question);
        }
    }
    return null;
}

function anchor(title) {
    return title.toLowerCase().replace(/[^\p{L}\p{N}_-]/gu, '');
}

function setStatus(lines, title, status) {
    const { topics } = parse(lines.join('\n'));
    const topic = topics.find(item => item.title === title);
    const index = lines.findIndex((line, position) => position > topic.start && position < topic.end
        && /^(当前专题|本专题|待练习)/.test(line));
    if (index >= 0) lines[index] = status;
    else lines.splice(topic.start + 1, 0, '', status);
}

function completeCategory(categoriesText, title) {
    const categoryTitle = title === 'Trie（字典树）' ? '字典树' : title;
    const display = title === '堆（优先队列）' ? '堆' : categoryTitle;
    const lines = categoriesText.split('\n');
    const index = lines.findIndex(line => {
        const match = line.match(/^- \[[ xX]\]\s+(.+)/);
        return match && (match[1] === categoryTitle || match[1].startsWith(`${categoryTitle}（`) || match[1].startsWith(`${categoryTitle} `));
    });
    if (index < 0) throw new Error(`专题分类缺失：${title}`);
    lines[index] = lines[index].replace(/^- \[[ xX]\]/, '- [x]');
    if (!lines[index].includes('(plan.md#')) {
        lines[index] += `—— 已完成 [${display}专题计划](plan.md#${anchor(title)})`;
    }
    return lines.join('\n').replace(/当前([^。\n]+)专题已完成，其余暂未勾选。/, (_, list) => {
        const completed = list.split('、');
        if (!completed.includes(display)) completed.push(display);
        return `当前${completed.join('、')}专题已完成，其余暂未勾选。`;
    });
}

// 只返回待写入的文本。调用方负责确认输入仍是当前工作区版本及记录自己的文件修改。
export function advancePracticePlan(planText, categoriesText, id, verdict) {
    if (verdict?.finished !== true || verdict.state !== 'SUCCESS'
        || verdict.status_msg !== 'Accepted' || verdict.timedOut !== false) {
        throw new Error('未取得本次最终 AC，不更新进度');
    }
    const plan = parse(planText);
    const current = activeTopic(plan);
    const { topic, question } = requested(plan, String(id));
    target(topic, question);
    const wasTopicCompleted = topic.questions.every(item => item.done || item.locked);
    plan.lines[question.line] = plan.lines[question.line].replace(/^(\s*- \[)[ xX](\])/, '$1x$2');
    question.done = true;
    const topicCompleted = topic.questions.every(item => item.done || item.locked);
    const next = getNextPracticeTarget(plan.lines.join('\n'));
    if (topicCompleted) categoriesText = completeCategory(categoriesText, topic.title);
    if (topic === current) {
        if (topicCompleted) {
            const following = next ? `下一专题：[${next.topic}](#${anchor(next.topic)})。` : '下一专题待选择。';
            setStatus(plan.lines, topic.title, `本专题全部非 Plus 题已完成。${following}`);
        } else {
            setStatus(plan.lines, topic.title, `当前专题：${topic.title}。下一题：${next.id}. ${next.title}，非 Plus。`);
        }
        if (next && next.topic !== topic.title) {
            setStatus(plan.lines, next.topic, `当前专题：${next.topic}。下一题：${next.id}. ${next.title}，非 Plus。`);
        }
    } else if (topicCompleted && !wasTopicCompleted) {
        setStatus(plan.lines, topic.title, '本专题全部非 Plus 题已完成。');
    }
    return { planText: plan.lines.join('\n'), categoriesText, topicCompleted, next };
}
