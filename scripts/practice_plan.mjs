const PLAN_LINK = /^\s*\d+\.\s+\[([^\]]+)\]\((plans\/([a-z][a-z0-9]*(?:_[a-z0-9]+)*)\.md)\)\s*$/;
const QUESTION = /^\s*- \[([ xX])\]\s+(🔒\s*)?\[(\d+)\.\s*([^\]]+)\]\(https:\/\/leetcode\.cn\/problems\/([a-z0-9]+(?:-[a-z0-9]+)*)\/?\)/;

function parseIndex(indexText) {
    const lines = indexText.split('\n');
    const directories = lines.map((line, index) => ({ line, index })).filter(item => item.line === '## 专题目录');
    if (directories.length !== 1) throw new Error('专题目录缺失或不唯一');
    const start = directories[0].index;
    const topics = [];
    const paths = new Set();
    const titles = new Set();
    for (const line of lines.slice(start + 1)) {
        if (/^##\s/.test(line)) break;
        if (!/^\s*\d+\./.test(line)) continue;
        const match = line.match(PLAN_LINK);
        if (!match) throw new Error('专题目录必须链接 plans/ 下的 snake_case Markdown 文件');
        if (paths.has(match[2]) || titles.has(match[1])) throw new Error('专题路径或名称重复');
        paths.add(match[2]);
        titles.add(match[1]);
        topics.push({ title: match[1], path: match[2], category: match[3] });
    }
    if (!topics.length) throw new Error('专题目录为空');
    const markers = lines.map((line, index) => ({ line, index })).filter(item => /^当前专题[：:]/.test(item.line));
    if (markers.length !== 1) throw new Error('当前专题标记缺失或不唯一');
    const marker = markers[0];
    let current = null;
    if (!/^当前专题[：:]\s*无(?:[。.]|$)/.test(marker.line)) {
        const link = marker.line.match(/^当前专题[：:]\s*\[([^\]]+)\]\(([^)]+)\)/);
        current = link && topics.find(topic => topic.path === link[2] && topic.title === link[1]);
        if (!current) throw new Error('当前专题不在目录中或名称不匹配');
    }
    return { lines, topics, current, marker: marker.index };
}

// 按索引顺序列出文件；调用方读取这些文件，不扫描目录或推断专题名称。
export function getPracticePlanPaths(indexText) {
    return parseIndex(indexText).topics.map(topic => topic.path);
}

function load(indexText, plansByPath) {
    const workspace = parseIndex(indexText);
    for (const topic of workspace.topics) {
        if (!plansByPath || !Object.hasOwn(plansByPath, topic.path) || typeof plansByPath[topic.path] !== 'string') {
            throw new Error(`专题文件缺失：${topic.path}`);
        }
        topic.lines = plansByPath[topic.path].split('\n');
        const headings = topic.lines.map((line, index) => ({ match: line.match(/^##\s+(.+?)\s*$/), index }))
            .filter(item => item.match);
        if (headings.length !== 1 || headings[0].match[1] !== topic.title) {
            throw new Error(`专题文件标题与索引不匹配：${topic.path}`);
        }
        topic.heading = headings[0].index;
        topic.questions = [];
        for (let index = topic.heading + 1; index < topic.lines.length; index++) {
            if (!/^\s*- \[[ xX]\]/.test(topic.lines[index])) continue;
            const match = topic.lines[index].match(QUESTION);
            if (!match) throw new Error(`题目格式无效：${topic.path}:${index + 1}`);
            topic.questions.push({
                id: match[3], title: match[4], slug: match[5], done: match[1].toLowerCase() === 'x',
                locked: Boolean(match[2]), line: index,
            });
        }
        if (!topic.questions.length) throw new Error(`专题没有题目：${topic.path}`);
    }
    return workspace;
}

function target(topic, question) {
    return {
        topic: topic.title, category: topic.category, planPath: topic.path,
        id: question.id, title: question.title, slug: question.slug,
        sourcePath: `libs/${topic.category}/problem_${question.id}.py`,
        testPath: `tests/${topic.category}/test_${question.id}.py`,
    };
}

function requested(workspace, argument) {
    if (typeof argument !== 'string' || !/^[1-9]\d*$/.test(argument.trim())) throw new Error('参数必须为一个正整数题号');
    const matches = workspace.topics.flatMap(topic => topic.questions
        .filter(question => question.id === argument.trim()).map(question => ({ topic, question })));
    if (matches.length !== 1) throw new Error(matches.length ? '目标题目不唯一' : '目标题目不在计划中');
    return matches[0];
}

function nextTarget(workspace) {
    const start = workspace.current ? workspace.topics.indexOf(workspace.current) : 0;
    for (const topic of workspace.topics.slice(start)) {
        const question = topic.questions.find(item => !item.done && !item.locked);
        if (question) {
            const resolved = requested(workspace, question.id);
            return target(resolved.topic, resolved.question);
        }
    }
    return null;
}

export function resolvePracticeTarget(indexText, plansByPath, argument = '') {
    const workspace = load(indexText, plansByPath);
    if (typeof argument !== 'string') throw new Error('参数必须为一个正整数题号');
    if (argument.trim()) {
        const resolved = requested(workspace, argument);
        return target(resolved.topic, resolved.question);
    }
    const question = workspace.current?.questions.find(item => !item.done && !item.locked);
    if (!question) return null;
    const resolved = requested(workspace, question.id);
    return target(resolved.topic, resolved.question);
}

export function getNextPracticeTarget(indexText, plansByPath) {
    return nextTarget(load(indexText, plansByPath));
}

function setStatus(topic, status) {
    const index = topic.lines.findIndex((line, position) => position > topic.heading && /^(当前专题|本专题|待练习)/.test(line));
    if (index >= 0) topic.lines[index] = status;
    else topic.lines.splice(topic.heading + 1, 0, '', status);
}

function completeCategory(categoriesText, topic) {
    const categoryTitle = topic.title === 'Trie（字典树）' ? '字典树' : topic.title;
    const display = topic.title === '堆（优先队列）' ? '堆' : categoryTitle;
    const lines = categoriesText.split('\n');
    const index = lines.findIndex(line => {
        const match = line.match(/^- \[[ xX]\]\s+(.+)/);
        return match && (match[1] === categoryTitle || match[1].startsWith(`${categoryTitle}（`) || match[1].startsWith(`${categoryTitle} `));
    });
    if (index < 0) throw new Error(`专题分类缺失：${topic.title}`);
    lines[index] = lines[index].replace(/^- \[[ xX]\]/, '- [x]');
    if (!lines[index].includes(`(${topic.path})`)) lines[index] += `—— 已完成 [${display}专题计划](${topic.path})`;
    return lines.join('\n').replace(/当前([^。\n]+)专题已完成，其余暂未勾选。/, (_, list) => {
        const completed = list.split('、');
        if (!completed.includes(display)) completed.push(display);
        return `当前${completed.join('、')}专题已完成，其余暂未勾选。`;
    });
}

// 返回新的索引、专题文本与分类；不写文件，未登记的输入文档原样保留。
export function advancePracticePlan(indexText, plansByPath, categoriesText, id, verdict) {
    if (verdict?.finished !== true || verdict.state !== 'SUCCESS' || verdict.status_msg !== 'Accepted' || verdict.timedOut !== false) {
        throw new Error('未取得本次最终 AC，不更新进度');
    }
    const workspace = load(indexText, plansByPath);
    const { topic, question } = requested(workspace, String(id));
    const wasTopicCompleted = topic.questions.every(item => item.done || item.locked);
    topic.lines[question.line] = topic.lines[question.line].replace(/^(\s*- \[)[ xX](\])/, '$1x$2');
    question.done = true;
    const topicCompleted = topic.questions.every(item => item.done || item.locked);
    const next = nextTarget(workspace);
    const updated = { ...plansByPath };
    if (topicCompleted) categoriesText = completeCategory(categoriesText, topic);
    if (topic === workspace.current) {
        if (topicCompleted) {
            const following = next ? `下一专题：[${next.topic}](${next.category}.md)。` : '下一专题待选择。';
            setStatus(topic, `本专题全部非 Plus 题已完成。${following}`);
        } else {
            setStatus(topic, `当前专题：${topic.title}。下一题：${next.id}. ${next.title}，非 Plus。`);
        }
        workspace.lines[workspace.marker] = next
            ? `当前专题：[${next.topic}](${next.planPath})。下一题：${next.id}. ${next.title}，非 Plus。`
            : '当前专题：无。下一专题待选择。';
        if (next && next.planPath !== topic.path) {
            const following = workspace.topics.find(item => item.path === next.planPath);
            setStatus(following, `当前专题：${following.title}。下一题：${next.id}. ${next.title}，非 Plus。`);
            updated[following.path] = following.lines.join('\n');
        }
    } else if (topicCompleted && !wasTopicCompleted) {
        setStatus(topic, '本专题全部非 Plus 题已完成。');
    }
    updated[topic.path] = topic.lines.join('\n');
    return { indexText: workspace.lines.join('\n'), plansByPath: updated, categoriesText, topicCompleted, next };
}
