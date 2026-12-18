// 在 OMP JavaScript Eval 中调用；browser 使用已连接的 Chrome Relay。
export async function readLeetCodeProblem(browser, slug) {
    if (!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(slug)) {
        throw new Error("题目 slug 格式错误");
    }
    const url = `https://leetcode.cn/problems/${slug}/`;
    const tab = await browser.open({ name: `problem-source-${slug}`, app: "relay" });
    let outcome, failure;
    try {
        // 只等待文档就绪，避免非必要资源阻塞；导航失败也会关闭自有标签。
        await tab.run(async ({ page }, url) => {
            await page.goto(url, { waitUntil: "domcontentloaded" });
        }, { args: [url] });
        const query = `{ question(titleSlug: ${JSON.stringify(slug)}) {
            questionFrontendId translatedTitle translatedContent difficulty isPaidOnly hints
            codeSnippets { langSlug code }
        } }`;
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
        const question = result.data?.question;
        const pythonTemplate = question?.codeSnippets?.find(x => x.langSlug === "python3")?.code;
        const difficulty = new Map([
            ["Easy", "简单"], ["Medium", "中等"], ["Hard", "困难"],
        ]).get(question?.difficulty);
        if (!question?.questionFrontendId || !question.translatedTitle ||
            !question.translatedContent || typeof question.isPaidOnly !== "boolean" ||
            !Array.isArray(question.hints) || !pythonTemplate || !difficulty) {
            throw new Error("源缺失：题面、难度、提示字段或 Python3 模板不完整");
        }
        const hints = [];
        for (let index = 1; index <= question.hints.length; index++) {
            const label = `提示 ${index}`;
            await tab.waitForText(label);
            let hint = await readHint(tab, label);
            if (!hint) {
                await tab.click(`text/${label}`);
                hint = await readHint(tab, label);
            }
            if (!hint || !/[\u3400-\u9fff]/.test(hint)) {
                throw new Error(`源缺失：官方中文${label}`);
            }
            hints.push(hint);
        }
        return outcome = {
            id: question.questionFrontendId, title: question.translatedTitle, url,
            statementHtml: question.translatedContent,
            hints, pythonTemplate, difficulty, isPaidOnly: question.isPaidOnly,
        };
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

async function readHint(tab, label) {
    return tab.evaluate(`(() => {
        const label = ${JSON.stringify(label)};
        let node = Array.from(document.querySelectorAll('*')).find(
            e => e.children.length === 0 && e.textContent.trim() === label
        );
        while (node) {
            const text = node.innerText?.trim() || '';
            if (text.startsWith(label + '\\n')) {
                const content = text.slice(label.length).trim();
                if (!/提示\\s+\\d+|相似题目|评论/.test(content)) return content;
                return null;
            }
            node = node.parentElement;
        }
        return null;
    })()`);
}
