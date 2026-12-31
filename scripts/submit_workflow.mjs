import { execFile } from 'node:child_process';
import { existsSync, readFileSync, mkdtempSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { promisify } from 'node:util';
import { getPracticePlanPaths, resolvePracticeTarget, getNextPracticeTarget, advancePracticePlan } from './practice_plan.mjs';
import { submitLeetCodeProblem } from './submit_leetcode_problem.mjs';
import { readLeetCodeProblem } from './read_leetcode_problem.mjs';

const execute = promisify(execFile);

function summarizeCheck({ name, status, stdout = '', stderr = '' }) {
    const summary = { name, status };
    if (name === 'pytest') {
        let counts;
        for (const line of stdout.matchAll(/^\s*(?:=+\s*)?\d+ (?:passed|failed|skipped|errors?|xfailed|xpassed|deselected)\b.*$/gm)) {
            if (!/\bin \d+(?:\.\d+)?s\b/.test(line[0])) continue;
            counts = Object.fromEntries(Array.from(
                line[0].matchAll(/\b(\d+) (passed|failed|skipped|errors?|xfailed|xpassed|deselected)\b/g),
                match => [match[2] === 'errors' ? 'error' : match[2], Number(match[1])],
            ));
        }
        if (counts) summary.counts = counts;
        const failedTests = [];
        for (const match of stdout.matchAll(/^FAILED\s+(\S+)/gm)) {
            failedTests.push(match[1].slice(0, 120));
            if (failedTests.length === 3) break;
        }
        if (failedTests.length) summary.failedTests = failedTests;
    }
    if (status === 'failed' || status === 'timeout') {
        const error = stdout.match(/^E\s+(.+)$/m)?.[1];
        const diagnostic = error ?? stdout.match(/^.*\berror:.*$/m)?.[0]
            ?? stderr.trim().match(/[^\r\n]+$/)?.[0]
            ?? stdout.match(/^\s*(\S[^\r\n]*)/m)?.[1];
        summary.diagnostic = (status === 'timeout'
            ? `检查超时${diagnostic ? '：' + diagnostic : ''}`
            : diagnostic ?? '检查失败；详情见 checks.json').slice(0, 240);
    }
    return summary;
}

export async function checkPracticeProblem(target) {
    let stdout, stderr, returncode = 0;
    try {
        ({ stdout, stderr } = await execute('uv', ['run', 'python', 'scripts/check_problem.py', target.category, target.id], {
            encoding: 'utf8', maxBuffer: 16 * 1024 * 1024,
        }));
    } catch (error) {
        if (error.code !== 1) throw error;
        ({ stdout, stderr } = error);
        returncode = 1;
    }
    const report = JSON.parse(stdout);
    const directory = mkdtempSync(join(tmpdir(), 'leetcode-check-'));
    const detailsPath = join(directory, 'checks.json');
    writeFileSync(detailsPath, JSON.stringify({ ...report, returncode, stderr }, null, 2));
    return {
        success: report.success,
        checks: report.checks.map(summarizeCheck),
        detailsPath,
    };
}

// 只编排判题、检查与只读预览；进度写入及选择性 Git 提交仍由调用方执行。
export async function runSubmitWorkflow(browser, argument = '', services = {}) {
    const read = services.read ?? (path => readFileSync(path, 'utf8'));
    const submit = services.submit ?? submitLeetCodeProblem;
    const check = services.check ?? checkPracticeProblem;
    const problem = services.problem ?? readLeetCodeProblem;
    const indexText = read('plan.md');
    const plansByPath = Object.fromEntries(getPracticePlanPaths(indexText).map(path => [path, read(path)]));
    const target = resolvePracticeTarget(indexText, plansByPath, argument);
    let verdict, progress, categoriesText;
    if (target) {
        verdict = await submit(browser, target.slug, target.sourcePath);
        if (!(verdict.finished === true && verdict.state === 'SUCCESS' && verdict.status_msg === 'Accepted' && verdict.timedOut === false)) {
            return { target, verdict };
        }
        categoriesText = read('categories.md');
        progress = advancePracticePlan(indexText, plansByPath, categoriesText, target.id, verdict);
    }
    const next = getNextPracticeTarget(progress?.indexText ?? indexText, progress?.plansByPath ?? plansByPath);
    // 两项失败独立保留；AC 后一个失败不得阻止另一项完成。
    const [checked, sourced] = await Promise.allSettled([
        target ? Promise.resolve().then(() => check(target)) : Promise.resolve(null),
        next ? Promise.resolve().then(() => {
            if (existsSync(next.sourcePath) && existsSync(next.testPath)) return { existing: true };
            return problem(browser, next.slug);
        }) : Promise.resolve(null),
    ]);
    const updates = {};
    if (progress) {
        if (progress.indexText !== indexText) updates['plan.md'] = progress.indexText;
        for (const [path, text] of Object.entries(progress.plansByPath)) {
            if (text !== plansByPath[path]) updates[path] = text;
        }
        if (progress.categoriesText !== categoriesText) updates['categories.md'] = progress.categoriesText;
    }
    return {
        target, verdict, next, updates,
        check: checked.status === 'fulfilled' ? checked.value : {
            error: checked.reason.message, cleanupWarning: checked.reason.cleanupWarning,
        },
        problem: sourced.status === 'fulfilled' ? sourced.value : {
            error: sourced.reason.message, cleanupWarning: sourced.reason.cleanupWarning,
        },
    };
}

export function summarizeSubmitWorkflow(result) {
    const { verdict, problem, updates, ...rest } = result;
    return {
        ...rest,
        verdict: verdict && {
            status: verdict.status_msg, finished: verdict.finished, timedOut: verdict.timedOut,
            correct: verdict.total_correct, total: verdict.total_testcases,
            runtime: verdict.status_runtime, memory: verdict.status_memory, url: verdict.url,
            lang: verdict.lang, pretty_lang: verdict.pretty_lang, cleanupWarning: verdict.cleanupWarning,
        },
        changedPaths: Object.keys(updates ?? {}),
        problem: problem && (problem.error || problem.existing ? problem : {
            id: problem.id, title: problem.title, isPaidOnly: problem.isPaidOnly,
            cleanupWarning: problem.cleanupWarning,
        }),
    };
}
