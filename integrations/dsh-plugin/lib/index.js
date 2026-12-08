/**
 * 新型配电系统恢复智能体（rs_agent）接入 DeepSeek Harness 的工具插件。
 *
 * 位置关系：DSH 是底座，本插件把 rs_agent 的转供分析能力注册成 DSH 工具，
 * 由 DSH 的智能体循环调用。数值一律来自 Python 侧（OpenDSS），插件只做
 * 「参数校验 → 起子进程 → 解析单行 JSON → 交给 DSH 渲染」。
 *
 * 与 Python 的约定见 rs_agent/bridge.py：
 *   python -m rs_agent.bridge <command>  ->  stdout 一行 JSON
 *
 * @module @deepseek-ai/dsh-tool-restore-agent
 */
import { spawn } from 'node:child_process';
import { defineTool } from '@deepseek-ai/dsh-tools';
/** Cordis 插件名。 */
export const name = 'tool-restore-agent';
/** 依赖的宿主服务。 */
export const inject = ['tools'];
function pythonPath() {
    return process.env.RS_PYTHON?.trim() || 'python';
}
function projectRoot() {
    return process.env.RS_PROJECT?.trim() || process.cwd();
}
function runBridge(args, signal) {
    return new Promise((resolve, reject) => {
        const child = spawn(pythonPath(), ['-m', 'rs_agent.bridge', ...args], {
            cwd: projectRoot(),
            env: { ...process.env, PYTHONUTF8: '1', PYTHONIOENCODING: 'utf-8' },
            signal,
            stdio: ['ignore', 'pipe', 'pipe'],
        });
        let out = '';
        let err = '';
        child.stdout?.on('data', (chunk) => { out += chunk.toString('utf8'); });
        child.stderr?.on('data', (chunk) => { err += chunk.toString('utf8'); });
        child.on('error', (e) => reject(e));
        child.on('close', (code) => {
            const line = out.trim().split(/\r?\n/).filter(Boolean).pop() ?? '';
            if (!line) {
                reject(new Error('rs_agent.bridge 无输出（exit=' + code + '）：' + err.slice(0, 400)));
                return;
            }
            let parsed;
            try {
                parsed = JSON.parse(line);
            }
            catch {
                reject(new Error('rs_agent.bridge 输出不是 JSON（exit=' + code + '）：' + line.slice(0, 400)));
                return;
            }
            if (parsed.ok === false) {
                const detail = parsed.error;
                reject(new Error(String(detail?.message ?? 'rs_agent.bridge 返回失败')));
                return;
            }
            resolve(parsed);
        });
    });
}
/** 统一输出：一段可读文本。as const 不能省，否则 required 被推成 boolean。 */
const TEXT_OUTPUT = {
    schema: {
        type: 'object',
        additionalProperties: false,
        properties: {
            text: { type: 'string', required: true, description: '面向读者的结果文本' },
        },
    },
    render: (_args, value) => [{ type: 'text', text: value.text }],
};
function summarize(payload) {
    if (typeof payload.text === 'string' && payload.text.trim())
        return payload.text;
    const { ok: _ok, ...rest } = payload;
    return JSON.stringify(rest, null, 2);
}
export function apply(ctx) {
    ctx.tools.register(defineTool({
        name: 'rs_agent_status',
        description: '查看新型配电系统恢复智能体的计算引擎（OpenDSS）与本地大模型是否可用。',
        parameters: {},
        output: TEXT_OUTPUT,
        async execute(_args, exec) {
            const r = await runBridge(['status'], exec.signal);
            return { text: summarize(r) };
        },
    }));
    ctx.tools.register(defineTool({
        name: 'rs_analyze_case',
        description: '对指定算例目录执行一次配网故障转供分析：故障隔离门禁、联络候选搜索、OpenDSS 三相潮流校核，返回候选与结论。',
        parameters: {
            case_dir: {
                type: 'string',
                required: true,
                description: '算例目录的绝对路径，目录内需有 case.json / snapshot.json / fault.json / rules.json',
            },
            out_dir: {
                type: 'string',
                description: '可选：结果输出目录；省略时不落盘',
            },
        },
        output: TEXT_OUTPUT,
        async execute(args, exec) {
            const argv = ['analyze', '--case', String(args.case_dir)];
            const out = args.out_dir;
            if (out)
                argv.push('--out', String(out));
            const r = await runBridge(argv, exec.signal);
            const summary = r.summary;
            const cands = r.candidates ?? [];
            const lines = [
                '结论：' + String(summary?.conclusion ?? '未知'),
                '候选数：' + String(summary?.candidate_count ?? 0) +
                    '（可复核 ' + String(summary?.reviewable ?? 0) +
                    ' / 条件 ' + String(summary?.conditional ?? 0) +
                    ' / 否决 ' + String(summary?.rejected ?? 0) + '）',
            ];
            for (const c of cands) {
                const gates = c.gates ?? [];
                const bad = gates.filter((g) => g.verdict !== 'pass')
                    .map((g) => String(g.gate) + '=' + String(g.verdict)).join('，');
                lines.push('- ' + String(c.id) + ' 经联络 ' + String(c.tie_id) +
                    '：恢复 ' + String(c.restored_load_kw) + ' kW，结论 ' + String(c.conclusion) +
                    (bad ? '（' + bad + '）' : ''));
            }
            return { text: lines.join('\n') };
        },
    }));
    ctx.tools.register(defineTool({
        name: 'rs_ask_results',
        description: '基于某次分析的结果目录提问，回答只复述结果中的数值；本地模型不可用时退回规则模板。',
        parameters: {
            run_dir: { type: 'string', required: true, description: '结果目录（含 result.json）' },
            question: { type: 'string', required: true, description: '问题，例如“哪个候选恢复的重要负荷最多”' },
        },
        output: TEXT_OUTPUT,
        async execute(args, exec) {
            const a = args;
            const r = await runBridge(['ask', '--run', a.run_dir, '--question', a.question], exec.signal);
            return { text: String(r.answer ?? '') + '\n[来源：' + String(r.source ?? '') + ']' };
        },
    }));
}
//# sourceMappingURL=index.js.map