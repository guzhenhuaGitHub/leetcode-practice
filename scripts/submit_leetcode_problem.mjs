import { execFileSync } from 'node:child_process';

const EXTRACT_CODE = String.raw`
import ast
import sys
import tokenize

with tokenize.open(sys.argv[1]) as stream:
    source = stream.read()
tree = ast.parse(source, filename=sys.argv[1])
raw = source.encode('utf-8')
offsets = [0]
for line in raw.split(b'\n'):
    offsets.append(offsets[-1] + len(line) + 1)

def main_guard(node):
    if not isinstance(node, ast.If) or not isinstance(node.test, ast.Compare):
        return False
    test = node.test
    if len(test.ops) != 1 or not isinstance(test.ops[0], ast.Eq):
        return False
    left, right = test.left, test.comparators[0]
    return any(
        isinstance(name, ast.Name) and name.id == '__name__'
        and isinstance(value, ast.Constant) and value.value == '__main__'
        for name, value in ((left, right), (right, left))
    )

platform_nodes = {
    'libs.binary_tree.tree_node': 'TreeNode',
    'libs.graph.node': 'Node',
}
ranges = []
for index, node in enumerate(tree.body):
    docstring = (index == 0 and isinstance(node, ast.Expr)
                 and isinstance(node.value, ast.Constant)
                 and isinstance(node.value.value, str))
    local_node_import = (
        isinstance(node, ast.ImportFrom)
        and node.level == 0
        and node.module in platform_nodes
        and len(node.names) == 1
        and node.names[0].name == platform_nodes[node.module]
        and node.names[0].asname in (None, platform_nodes[node.module])
    )
    if docstring or main_guard(node) or local_node_import:
        start = offsets[node.lineno - 1] + node.col_offset
        end = offsets[node.end_lineno - 1] + node.end_col_offset
        if raw[end:end + 1] == b';':
            end += 1
            while raw[end:end + 1] in (b' ', b'\t'):
                end += 1
        ranges.append((start, end))

parts = []
cursor = 0
for start, end in ranges:
    parts.append(raw[cursor:start])
    cursor = end
parts.append(raw[cursor:])
code = b''.join(parts).decode('utf-8').strip()
if not code:
    raise ValueError('去掉题面和本地入口后没有可提交代码')
sys.stdout.write(code + '\n')
`;

// 在 OMP JavaScript Eval 中调用；一次调用会创建一次真实判题提交。
export async function submitLeetCodeProblem(browser, slug, sourcePath) {
    if (!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(slug)) {
        throw new Error('题目 slug 格式错误');
    }
    const match = sourcePath.match(/(?:^|\/)problem_(\d+)\.py$/);
    if (!match) throw new Error('源文件名必须为 problem_<题号>.py');
    const code = execFileSync('uv', ['run', 'python', '-c', EXTRACT_CODE, sourcePath], {
        encoding: 'utf8', timeout: 10_000,
    });
    const tab = await browser.open({ name: `problem-submit-${slug}`, app: 'relay' });
    let attempted = false, submissionId, submissionUrl;
    let outcome, failure;
    try {
        try {
            await tab.run(async ({ page }, url) => {
                await page.goto(url, { waitUntil: 'domcontentloaded' });
            }, { args: [`https://leetcode.cn/problems/${slug}/`] });
            const query = `{ userStatus { isSignedIn } question(titleSlug: ${JSON.stringify(slug)}) {
                questionFrontendId questionId titleSlug codeSnippets { langSlug }
            } }`;
            const metadata = await request(tab, '/graphql/', { query });
            if (metadata.errors?.length) throw new Error(JSON.stringify(metadata.errors));
            if (metadata.data?.userStatus?.isSignedIn !== true) {
                throw new Error('LeetCode 未登录，未提交');
            }
            const question = metadata.data.question;
            if (question?.questionFrontendId !== match[1] || question.titleSlug !== slug) {
                throw new Error('题目与源文件题号不匹配，未提交');
            }
            if (!question.questionId || !question.codeSnippets?.some(item => item.langSlug === 'python3')) {
                throw new Error('源缺失：内部题目 ID 或 Python3 支持，未提交');
            }
            // 先检查凭据，再标记提交尝试；凭据始终留在页面内。
            const hasCsrf = await tab.evaluate(`document.cookie.split(';').some(
                item => item.trim().startsWith('csrftoken=') && item.trim().length > 10
            )`);
            if (!hasCsrf) throw new Error('CSRF 凭据缺失，未提交');
            attempted = true;
            const submitted = await request(tab, `/problems/${slug}/submit/`, {
                lang: 'python3', question_id: question.questionId, typed_code: code,
            });
            if (!submitted.submission_id) {
                throw new Error(submitted.error || '提交响应未返回 submission_id');
            }
            submissionId = String(submitted.submission_id);
            submissionUrl = `https://leetcode.cn/submissions/detail/${encodeURIComponent(submissionId)}/`;
            const deadline = Date.now() + 60_000;
            let result;
            while (true) {
                const remaining = deadline - Date.now();
                if (remaining <= 0) {
                    return outcome = { ...result, submission_id: submissionId, url: submissionUrl, timedOut: true };
                }
                try {
                    result = await request(tab,
                        `/submissions/detail/${encodeURIComponent(submissionId)}/v2/check/`,
                        undefined, Math.min(10_000, remaining));
                } catch (error) {
                    if (Date.now() < deadline) throw error;
                    continue;
                }
                if (Date.now() >= deadline) continue;
                if (result.finished === true || ['FAILURE', 'REVOKED'].includes(result.state)) {
                    return outcome = { ...result, submission_id: submissionId, url: submissionUrl, timedOut: false };
                }
                await new Promise(resolve => setTimeout(resolve,
                    Math.min(1000, Math.max(0, deadline - Date.now()))));
            }
        } catch (error) {
            failure = error;
            throw error;
        } finally {
            try {
                await tab.close();
            } catch (error) {
                const warning = `标签清理失败：${error.message}`;
                if (failure) failure.cleanupWarning = warning;
                else outcome.cleanupWarning = warning;
            }
        }
    } catch (error) {
        if (attempted) {
            error.submissionAttempted = true;
            error.message += '；提交请求已发送，请核对记录，勿自动重试';
            if (submissionId) {
                error.submissionId = submissionId;
                error.url = submissionUrl;
                error.message += `；submission_id=${submissionId}，${submissionUrl}`;
            }
        }
        throw error;
    }
}

async function request(tab, path, body, timeoutMs = 10_000) {
    return tab.evaluate(`(async () => {
        const cookie = document.cookie.split(';').map(item => item.trim())
            .find(item => item.startsWith('csrftoken='));
        const csrf = cookie ? decodeURIComponent(cookie.slice(10)) : '';
        const controller = new AbortController();
        const timer = setTimeout(() => controller.abort(), ${timeoutMs});
        try {
            const response = await fetch(${JSON.stringify(path)}, {
                method: ${JSON.stringify(body === undefined ? 'GET' : 'POST')},
                credentials: 'same-origin', signal: controller.signal,
                headers: { 'Content-Type': 'application/json',
                    ...(csrf && ${body !== undefined} ? { 'X-CSRFToken': csrf } : {}) },
                body: ${body === undefined ? 'undefined' : JSON.stringify(JSON.stringify(body))},
            });
            if (!response.ok) throw new Error('LeetCode HTTP ' + response.status);
            return await response.json();
        } finally {
            clearTimeout(timer);
        }
    })()`);
}
