# -*- coding: utf-8 -*-
"""恢复智能体的 MCP stdio 服务器。

协议：JSON-RPC 2.0，按行分隔（MCP stdio 传输）。
工具：
  restore_capabilities / restore_list_cases / restore_analyze / restore_kb_search
"""
from __future__ import annotations

import json
import sys
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "tools"))

import core  # noqa: E402

from case_catalog import available_cases, builtin_cases, native_files
import workflow

RUNS = ROOT / "var" / "runs"
IDENTIFIER = {"type": "string", "minLength": 1, "maxLength": 120}
RUN = {"type": "string", "pattern": "^[0-9a-f]{24}$"}


def spec(name, description, fields=None, required=()):
    return {"name": name, "description": description,
            "inputSchema": {"type": "object", "properties": fields or {},
                            "required": list(required), "additionalProperties": False}}


TOOLS = [
    spec("restore_workflow", "读取 V1.2 恢复业务流、数据包和阶段门禁。收到恢复任务时先调用本工具。"),
    spec("restore_capabilities", "查询恢复智能体的计算范围和本机引擎依赖。"),
    spec("restore_list_cases", "列出内置算例、导入模型和桌面自拟算例的准确名称、业务输入及随附的 OpenDSS 文件。"),
    spec("restore_validate_inputs", "按任务、断面、故障隔离和规则预检输入包，返回阻断项，不生成结论。",
         {"case": IDENTIFIER}, ("case",)),
    spec("restore_analyze", "按 V1.2 顺序完成离线转供推演，逐状态校核并发布归档。仅接受已登记的网络模型。",
         {"case": IDENTIFIER}, ("case",)),
    spec("restore_query_results", "按固定运行版本查询方案、动作、三相证据及负荷服务。结果无现场操作授权。",
         {"run_id": RUN, "table": {"enum": ["summary", *workflow.TABLES]},
          "candidate_id": IDENTIFIER, "limit": {"type": "integer", "minimum": 1, "maximum": 200},
          "offset": {"type": "integer", "minimum": 0}}, ("run_id",)),
    spec("restore_replan_from_feedback", "根据同项目新导入的观测断面重新预检和推演，引用旧运行并保留历史。",
         {"case": IDENTIFIER, "previous_run_id": RUN}, ("case", "previous_run_id")),
    spec("restore_kb_search", "检索本地知识库，返回来源、片段和索引。文献用于研究解释。",
         {"query": {"type": "string", "maxLength": 500}, "k": {"type": "integer", "minimum": 1, "maximum": 10}},
         ("query",)),
]


def case_models() -> dict[str, Path]:
    return available_cases(HERE / "cases")


def selected_case(args) -> Path:
    case = case_models().get(args.get("case"))
    if case is None:
        raise ValueError("请在库中选择已登记的算例，或在网络模型中导入新的输入包")
    return case


def do_capabilities(_args):
    return {"service": "restore-agent", "version": workflow.VERSION, "scope": workflow.SCOPE,
            "engines": workflow.engine_versions(), "dispatch_authorized": False,
            "out_of_scope": ["多联络联合优化", "多电压等级与复杂设备", "构网孤岛", "在线发令",
                             "保护定值、同期和动态校核须专项取证"]}


def do_list_cases(_args):
    models = case_models()
    packaged = builtin_cases()
    inputs = []
    for name, path in models.items():
        package = {"case": name, "files": [filename for filename in workflow.workflow_description()["data_files"]
                                          if (path / filename).is_file()]}
        if packaged.get(name) == path:
            package.update({"source": "内置算例", "opendss_files": list(native_files(path))})
        inputs.append(package)
    return {"cases": list(models), "input_packages": inputs}


def do_analyze(args):
    return workflow.analyze(selected_case(args), RUNS)


def do_query(args):
    return workflow.query(RUNS, args["run_id"], args.get("table", "summary"),
                          candidate=args.get("candidate_id"), limit=args.get("limit", 50), offset=args.get("offset", 0))


def do_replan(args):
    return workflow.analyze(selected_case(args), RUNS, parent=workflow.load_result(RUNS, args["previous_run_id"]))


def do_kb(args):
    import kb
    query = str(args.get("query", "")).strip()[:500]
    count = min(10, max(1, int(args.get("k", 5))))
    hits = kb.search(query, count)
    return {"query": query, "hits": hits, "count": len(hits)}


HANDLERS = {
    "restore_workflow": lambda _args: workflow.workflow_description(),
    "restore_capabilities": do_capabilities,
    "restore_list_cases": do_list_cases,
    "restore_validate_inputs": lambda args: workflow.validation_result(selected_case(args)),
    "restore_analyze": do_analyze,
    "restore_query_results": do_query,
    "restore_replan_from_feedback": do_replan,
    "restore_kb_search": do_kb,
}


def send(obj):
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def reply(rid, result):
    send({"jsonrpc": "2.0", "id": rid, "result": result})


def error(rid, code, message):
    send({"jsonrpc": "2.0", "id": rid, "error": {"code": code, "message": message}})


def handle(msg):
    method = msg.get("method")
    rid = msg.get("id")
    params = msg.get("params") or {}
    if method == "initialize":
        reply(rid, {
            "protocolVersion": params.get("protocolVersion", "2024-11-05"),
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "restore-agent", "version": "0.1.0"},
        })
    elif method == "notifications/initialized":
        return
    elif method == "tools/list":
        reply(rid, {"tools": TOOLS})
    elif method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}
        fn = HANDLERS.get(name)
        if not fn:
            error(rid, -32601, "unknown tool: %s" % name)
            return
        try:
            out = fn(args)
            reply(rid, {"content": [{"type": "text", "text": json.dumps(out, ensure_ascii=False, indent=2)}],
                        "isError": False})
        except Exception as exc:  # noqa: BLE001
            reply(rid, {"content": [{"type": "text", "text": "%s: %s" % (type(exc).__name__, exc)}],
                        "isError": True})
    elif method == "ping":
        reply(rid, {})
    elif rid is not None:
        error(rid, -32601, "method not found: %s" % method)


def main():
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    for line in sys.stdin:
        line = line.strip().lstrip('\ufeff')
        if not line:
            continue
        try:
            msg = json.loads(line)
        except Exception:
            continue
        try:
            handle(msg)
        except Exception:
            traceback.print_exc(file=sys.stderr)


if __name__ == "__main__":
    main()
