// 在 OMP JavaScript Eval 中调用；只读本人账号，不提交、不修改计划、不导出凭据。
export async function readLeetCodeAccountStatus(browser, candidates) {
    if (!Array.isArray(candidates) || !candidates.length) throw new Error('候选题不能为空');
    const ids = new Set();
    const slugs = new Set();
    const selected = candidates.map(candidate => {
        const id = String(candidate?.id);
        const slug = candidate?.slug;
        if (!/^[1-9]\d*$/.test(id) || typeof slug !== 'string'
            || !/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(slug)) {
            throw new Error('候选题必须包含正整数题号及合法 slug');
        }
        if (ids.has(id) || slugs.has(slug)) throw new Error('候选题题号或 slug 重复');
        ids.add(id);
        slugs.add(slug);
        return { id, slug };
    });
    const tab = await browser.open({ name: 'leetcode-account-status', app: 'relay' });
    let outcome, failure;
    try {
        await tab.run(async ({ page }, url) => {
            await page.goto(url, { waitUntil: 'domcontentloaded' });
        }, { args: ['https://leetcode.cn/problemset/'] });
        const login = await request(tab, 'query { userStatus { isSignedIn } }');
        if (login.data?.userStatus?.isSignedIn !== true) throw new Error('LeetCode 未登录或登录态字段缺失');
        const query = 'query { ' + selected.map((question, index) =>
            `q${index}: question(titleSlug: ${JSON.stringify(question.slug)}) {
                questionFrontendId translatedTitle status isPaidOnly
            }`).join(' ') + ' }';
        const result = await request(tab, query);
        const questions = selected.map((candidate, index) => {
            const question = result.data?.[`q${index}`];
            if (question?.questionFrontendId !== candidate.id
                || typeof question.translatedTitle !== 'string' || !question.translatedTitle.trim()
                || ![null, 'ac', 'notac'].includes(question.status)
                || typeof question.isPaidOnly !== 'boolean') {
                throw new Error(`源缺失或题号不匹配：${candidate.id}`);
            }
            return {
                ...candidate, title: question.translatedTitle,
                status: question.status, isPaidOnly: question.isPaidOnly,
            };
        });
        return outcome = { questions };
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
}

async function request(tab, query) {
    const result = await tab.evaluate(`(async () => {
        const controller = new AbortController();
        const timer = setTimeout(() => controller.abort(), 10_000);
        try {
            const response = await fetch('/graphql/', {
                method: 'POST', credentials: 'same-origin', signal: controller.signal,
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ query: ${JSON.stringify(query)} })
            });
            if (!response.ok) throw new Error('GraphQL HTTP ' + response.status);
            return await response.json();
        } finally {
            clearTimeout(timer);
        }
    })()`);
    if (result.errors?.length) throw new Error(JSON.stringify(result.errors));
    return result;
}
