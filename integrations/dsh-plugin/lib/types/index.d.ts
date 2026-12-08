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
import type { Context } from '@deepseek-ai/cordis';
/** Cordis 插件名。 */
export declare const name = "tool-restore-agent";
/** 依赖的宿主服务。 */
export declare const inject: string[];
export declare function apply(ctx: Context): void;
//# sourceMappingURL=index.d.ts.map