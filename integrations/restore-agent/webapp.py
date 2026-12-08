"""Local library, model catalog, plugin status, and restoration results."""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
import tempfile
from datetime import datetime
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlparse

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CASES = HERE / "cases"
RUNS = ROOT / "var" / "runs"
DSS_MODELS = HERE / "dss-models"
MODEL_FILES = ("case.json", "snapshot.json", "fault.json", "rules.json", "task.json")
MAX_UPLOAD = 8 * 1024 * 1024
DESKTOP_ORIGINS = {f"http://127.0.0.1:{port}" for port in (*range(8911, 8926), *range(8931, 8946))}
sys.path.insert(0, str(ROOT / "tools"))

from case_catalog import available_cases, builtin_cases, desktop_cases, native_files
import core
import kb
import workflow
import study
import replay
import dss_library
from contract import input_schema, read_bundle
from mcp_server import TOOLS

CSS = """
:root{color-scheme:dark;--bg:#171819;--card:#1d1f20;--line:#353739;--ink:#f0f1f0;--muted:#b4b9b8;--brand:#3f7760;--active:#303732}
@media(prefers-color-scheme:light){:root{color-scheme:light;--bg:#f8faf9;--card:#fff;--line:#d9dfdc;--ink:#1d2b24;--muted:#525d58;--brand:#31644f;--active:#e7efe9}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.65 "Microsoft YaHei UI",Segoe UI,sans-serif}
main{max-width:1220px;margin:0 auto;padding:30px clamp(18px,4vw,40px) 48px}
h1{margin:0 0 16px;font-size:25px;font-weight:500}
h2{margin:0 0 8px;font-size:17px;font-weight:500}
p{margin:6px 0 14px}
nav,.actions{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:16px}
a,.muted{color:var(--muted)}
a.button,button{display:inline-block;border:1px solid var(--line);border-radius:8px;padding:7px 12px;color:var(--ink);background:transparent;text-decoration:none;font:inherit;cursor:pointer}
a.button:hover,button:hover,[aria-current="page"]{background:var(--active)!important}
a.button.primary,button.primary{background:var(--brand);border-color:var(--brand);color:#fff}
a.button.primary:hover,button.primary:hover{background:#376c55!important}
input{min-width:0;border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:8px;padding:8px 11px;font:inherit}
.search{width:min(100%,410px)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr));gap:14px}
.card,.empty{border:1px solid var(--line);border-radius:12px;padding:18px;background:var(--card)}
.empty{color:var(--muted);text-align:center;padding:26px}
pre{white-space:pre-wrap;overflow-wrap:anywhere;color:var(--muted);margin:10px 0}
table{width:100%;border-collapse:collapse}
th,td{text-align:left;padding:9px 10px;border-bottom:1px solid var(--line)}
th{color:var(--muted);font-weight:500}
label{display:block;margin:8px 0}
summary{cursor:pointer}
select{max-width:100%;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--ink);padding:7px 10px;font:inherit}
.study-form{display:grid;gap:16px}
.study-form fieldset{min-width:0;margin:0;border:1px solid var(--line);border-radius:12px;padding:14px}
.study-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,245px),1fr));gap:0 16px}
.study-grid input,.study-grid select{display:block;width:100%}
.study-scroll{max-height:320px;overflow:auto}
.study-row{display:grid;grid-template-columns:minmax(120px,1fr) max-content max-content;align-items:center;gap:12px;border-bottom:1px solid var(--line)}
.study-form .actions{margin:3px 0}
button:disabled{opacity:.55;cursor:default}
.feeder-frame{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px}
.feeder-frame svg{display:block;width:100%;height:clamp(320px,58vh,680px);touch-action:none;cursor:grab}
.feeder-frame svg:active{cursor:grabbing}
.feeder-branch{stroke:#536167;stroke-width:2;vector-effect:non-scaling-stroke;cursor:pointer}
.feeder-bus,.feeder-source{fill:#788087;stroke-width:2;stroke:var(--card);vector-effect:non-scaling-stroke;cursor:pointer}
.feeder-branch.energized{stroke:#6686b8}
.feeder-bus.energized,.feeder-source.energized{fill:#6686b8}
.feeder-branch.restored{stroke:#33a779}
.feeder-bus.restored{fill:#33a779}
.feeder-branch.outage{stroke-dasharray:5 4}
.feeder-branch.fault{stroke:#d35a75;stroke-width:3}
.feeder-bus.fault{fill:#d35a75}
.feeder-branch.violation{stroke:#d98635;stroke-width:3}
.feeder-bus.violation,.feeder-source.violation{fill:#d98635}
.feeder-branch.selected,.feeder-bus.selected,.feeder-source.selected{stroke:var(--ink);stroke-width:4}
.feeder-label{fill:var(--muted);font-size:12px;pointer-events:none}
.graph-legend{display:flex;flex-wrap:wrap;gap:8px 20px;color:var(--muted)}
.graph-key::before{content:"";display:inline-block;vertical-align:middle;width:10px;height:10px;border-radius:50%;margin-right:6px;background:var(--key)}
.evidence-panel{margin-top:12px;overflow:auto}
"""

IMPORT_SCRIPT = """
const form = document.querySelector('#model-import');
form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const status = document.querySelector('#import-status');
  const submit = form.querySelector('button');
  submit.disabled = true;
  try {
    const files = Array.from(form.elements.modelFiles.files);
    if (files.length > 5 || files.reduce((size, file) => size + file.size, 0) > 8 * 1024 * 1024) {
      throw new Error('最多选择五个 JSON 文件，总大小不超过 8 MB');
    }
    const documents = {};
    for (const file of files) {
      if (Object.hasOwn(documents, file.name)) throw new Error('请选择文件名各不相同的 JSON 文件');
      documents[file.name] = await file.text();
    }
    const response = await fetch('/import-model', {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({name: form.elements.modelName.value, files: documents}),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error);
    location.assign('/kb?tab=network');
  } catch (error) {
    status.textContent = error.message;
    submit.disabled = false;
  }
});
"""


def esc(value: object) -> str:
    return escape(str(value if value is not None else ""), quote=True)


def page(title: str, body: str) -> bytes:
    return (f"<!doctype html><html lang='zh-CN'><meta charset='utf-8'>"
            f"<meta name='viewport' content='width=device-width,initial-scale=1'>"
            f"<title>{esc(title)}</title><style>{CSS}</style>"
            f"<main><h1>{esc(title)}</h1>{body}</main></html>").encode("utf-8")


def link(label: str, target: str, *, active=False, primary=False) -> str:
    css = "button primary" if primary else "button"
    current = " aria-current='page'" if active else ""
    return f"<a class='{css}' href='{esc(target)}'{current}>{esc(label)}</a>"


def empty(message: str) -> str:
    return f"<p class='empty'>{esc(message)}</p>"


def model_dirs() -> dict[str, Path]:
    return available_cases(CASES)


def import_model(request: dict) -> None:
    name = request["name"].strip()
    files = request["files"]
    if (not name or len(name) > 64 or name.startswith(".") or name.endswith(".")
            or any(ord(char) < 32 or char in '<>:"/\\|?*' for char in name)
            or Path(name).is_reserved()):
        raise ValueError("模型名称不能包含路径符号或 Windows 保留名称")
    if "case.json" not in files or not set(files).issubset(MODEL_FILES):
        raise ValueError("请选择 case.json 和可选的 snapshot.json、fault.json、rules.json、task.json")
    documents = {filename: json.loads(content) for filename, content in files.items()}
    if not all(isinstance(document, dict) for document in documents.values()):
        raise ValueError("模型文件的顶层内容必须是 JSON 对象")
    if not documents["case.json"].get("buses") or not documents["case.json"].get("sources"):
        raise ValueError("case.json 需要提供母线（buses）和电源（sources）")
    documents["case.json"].setdefault("name", name)
    CASES.mkdir(parents=True, exist_ok=True)
    target = CASES / name
    if target.exists() or name.casefold() in {key.casefold() for key in builtin_cases()}:
        raise ValueError("已存在同名网络模型")
    with tempfile.TemporaryDirectory(prefix=".import-", dir=CASES) as temporary:
        staging = Path(temporary)
        for filename, document in documents.items():
            (staging / filename).write_text(json.dumps(document, ensure_ascii=False, indent=2), encoding="utf-8")
        try:
            core.load_case(staging)
        except (AttributeError, KeyError, TypeError, ValueError, ArithmeticError) as error:
            raise ValueError("模型字段或拓扑无效，请核对输入包中的 JSON 文件") from error
        staging.rename(target)


def knowledge_counts() -> tuple[int, int]:
    if not kb.DB_PATH.is_file():
        return (0, 0)
    with sqlite3.connect(kb.DB_PATH.resolve().as_uri() + "?mode=ro", uri=True) as conn:
        return tuple(conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0] for table in ("docs", "chunks"))


def source_link(item: dict) -> str:
    url = item.get("source_url")
    if not isinstance(url, str) or urlparse(url).scheme != "https":
        return ""
    return f"<a href='{esc(url)}' target='_blank' rel='noopener noreferrer'>查看出处</a>"


def knowledge_section(query: str, category: str = "") -> str:
    links = "<nav aria-label='知识来源类型'>" + "".join(
        link(label, "/kb?" + urlencode({"tab": "knowledge", "category": value}), active=category == value)
        for value, label in (("", "全部"), ("工程资料", "工程资料"), ("文献", "文献"), ("书籍", "书籍"),
                             ("标准", "标准"), ("技术手册", "技术手册"))) + "</nav>"
    form = ("<form class='actions' action='/kb'><input type='hidden' name='tab' value='knowledge'>"
            f"<input class='search' name='q' type='search' aria-label='检索知识库' value='{esc(query)}'"
            " placeholder='检索故障隔离、冷负荷或三相校核'><button class='primary'>检索</button></form>")
    if query:
        hits = kb.search(query, 10)
        cards = "".join(f"<article class='card'><h2>{esc(hit['title'])}</h2>"
                        f"<p class='muted'>第 {hit['seq']} 段 {esc(hit.get('format'))} · {esc(hit.get('citation'))}</p>"
                        f"<pre>{esc(hit['text'][:600])}</pre>{source_link(hit)}</article>" for hit in hits)
        return links + form + (cards or empty("没有找到相关资料"))
    docs, chunks = knowledge_counts()
    entries = {}
    for item in kb.bibliography().values():
        if category and item["category"] != category:
            continue
        current = entries.setdefault(item["id"], dict(item, has_full_text=False))
        current["has_full_text"] |= item.get("format") == "公开原文"
    cards = "".join(f"<article class='card'><h2>{esc(row['title'])}</h2>"
                    f"<p>{esc(row['category'])} · {esc(row.get('stages'))}</p>"
                    f"<p class='muted'>{esc(row.get('citation'))}</p>"
                    f"<p>{'公开原文已收录' if row['has_full_text'] else esc(row['format'])}</p>"
                    f"{source_link(row)}</article>" for row in entries.values())
    return links + form + f"<p class='muted'>{docs} 份可检索资料 · {chunks} 个片段</p>" + (
        f"<div class='grid'>{cards}</div>" if cards else empty("暂无该类知识资料"))


def network_section(models: dict[str, Path]) -> str:
    form = """
<details class='card'><summary>导入网络模型</summary>
<form id='model-import'>
<label>模型名称 <input name='modelName' required maxlength='64'></label>
<label>模型文件 <input name='modelFiles' type='file' accept='.json,application/json' multiple required></label>
<p class='muted'>请选择 case.json，以及任务资料 task.json、snapshot.json、fault.json、rules.json。流程预检会列出缺失项。</p>
<button class='primary'>导入模型</button><span id='import-status' role='status'></span>
</form></details>
"""
    cards = []
    examples = desktop_cases()
    for name, model in models.items():
        href = "/kb?" + urlencode({"tab": "network", "model": name})
        source = "<p class='muted'>桌面自拟算例</p>" if examples.get(name) == model else ""
        cards.append(f"<article class='card'><h2>{esc(name)}</h2>{source}{link('查看原始数据', href)}"
                     f"{link('业务预检', '/workflow?' + urlencode({'model': name}))}</article>")
    model_list = "<div class='grid'>" + "".join(cards) + "</div>" if cards else empty("暂无已导入的网络模型")
    return form + "<br>" + model_list + f"<script>{IMPORT_SCRIPT}</script>"


def render_model_files(model: Path) -> str:
    return "".join(f"<details class='card'><summary>{filename}</summary>"
                   f"<pre>{esc((model / filename).read_text(encoding='utf-8'))}</pre></details>"
                   for filename in MODEL_FILES if (model / filename).is_file())


def builtin_section(catalog: dict[str, Path], name: str) -> str:
    model = catalog.get(name)
    if name and model is None:
        return empty("未找到该内置算例") + link("返回内置算例", "/kb?tab=builtin")
    if model:
        description = (model / "description.txt").read_text(encoding="utf-8")
        sources = "".join(
            f"<details class='card'><summary>{esc(filename)}</summary>"
            f"{link('下载 ' + filename, '/builtin-dss?' + urlencode({'model': name, 'file': filename}))}"
            f"<pre>{esc(file.read_text(encoding='utf-8'))}</pre></details>"
            for filename, file in native_files(model).items()
        )
        workflow_url = "/workflow?" + urlencode({"model": name})
        source_section = (f"<h2>OpenDSS 原生文件</h2><p>每个 DSS 文件都是可独立编译的潮流快照。</p>{sources}"
                          if sources else "")
        return (f"<nav>{link('返回内置算例', '/kb?tab=builtin')}{link('业务预检', workflow_url, primary=True)}</nav>"
                f"<h2>{esc(name)}</h2><p>{esc(description)}</p><h2>恢复业务输入</h2>"
                f"{render_model_files(model)}{source_section}")
    items = []
    for title, folder in catalog.items():
        description = (folder / "description.txt").read_text(encoding="utf-8")
        sources = native_files(folder)
        format_label = f"<p class='muted'>OpenDSS 原生文件 {len(sources)} 份</p>" if sources else ""
        detail = "/kb?" + urlencode({"tab": "builtin", "model": title})
        preflight = "/workflow?" + urlencode({"model": title})
        items.append(f"<article class='card'><h2>{esc(title)}</h2><p>{esc(description)}</p>{format_label}"
                     f"<div class='actions'>{link('查看原始数据', detail)}{link('业务预检', preflight)}</div></article>")
    return f"<div class='grid'>{''.join(items)}</div>" if items else empty("暂无内置算例")


def dss_section(key: str) -> str:
    models = dss_library.catalog(DSS_MODELS)
    if key and key not in models:
        return empty("未找到该 OpenDSS 模型") + link("返回模型库", "/kb?tab=dss")
    if key:
        manifest = models[key]
        summary = json.loads((DSS_MODELS / key / "baseline.json").read_text(encoding="utf-8"))
        rows = "".join(f"<tr><td>{esc(bus['name'])}</td><td>{bus['kv_ln']:.4f}</td><td>"
                       + " · ".join(f"{row['phase']} 相 {row['pu']:.5f}" for row in bus["phases"])
                       + "</td></tr>" for bus in summary["buses"])
        downloads = "".join(link(filename, "/native-dss-file?" + urlencode({"key": key, "file": filename}))
                            for filename in manifest["files"])
        source = source_link(manifest)
        special = set(summary["classes"]) & dss_library.COMPLEX
        if special:
            conversion = "<p>保留变压器、调压器和其他原生器件，适用于基准潮流复算。该网架需要更广的恢复建模范围。</p>"
        else:
            inputs = (("available_kva","可用容量（kVA）"),("reserve_kva","预留容量（kVA）"),
                      ("p_limit_kw","有功限值（kW）"),("q_limit_kvar","无功限值（kvar）"))
            conversion = (f"<details class='card'><summary>生成恢复任务模板</summary>"
                          "<p>填写实际允许的参考电源限额。转换通过逐相电压对照后，可在任务表单里指定故障和操作资格。</p>"
                          f"<form id='dss-convert'><input type='hidden' name='key' value='{esc(key)}'>"
                          + "".join(f"<label>{label} <input name='{name}' type='number' min='0' step='any' required></label>"
                                    for name,label in inputs)
                          + "<button class='primary'>转换并打开任务表单</button><span role='status'></span></form></details>")
        return (
            f"<nav>{link('返回 OpenDSS 模型', '/kb?tab=dss')}</nav><h2>{esc(manifest['title'])}</h2>"
            f"<p>入口 {esc(summary['entry'])} · {summary['bus_count']} 个母线 · {summary['phase_node_count']} 个相节点 · 潮流收敛</p>"
            f"<p>模型负荷 {summary['configured_load_kw']:.2f} kW / {summary['configured_load_kvar']:.2f} kvar · "
            f"电源输入 {summary['input_kw']:.2f} kW / {summary['input_kvar']:.2f} kvar · "
            f"带电节点电压 {format_quantity(summary['energized_voltage_min'])}–{format_quantity(summary['energized_voltage_max'])} p.u.</p>"
            f"<p class='muted'>输入指纹 {esc(summary['model_id'])} {source}</p><nav>{downloads}</nav>"
            f"<form id='dss-recompute' class='actions'><input type='hidden' name='key' value='{esc(key)}'>"
            "<button class='primary'>复算原生潮流</button><span role='status'></span></form>"
            f"{conversion}<details class='card' open><summary>逐相母线电压（p.u.）</summary>"
            f"<div class='study-scroll'><table><tr><th>母线</th><th>基准相电压（kV）</th><th>相别与电压</th></tr>{rows}"
            "</table></div></details><script src='/dss-library.js'></script>"
        )
    entries = []
    for ident, item in models.items():
        baseline = json.loads((DSS_MODELS / ident / "baseline.json").read_text(encoding="utf-8"))
        target = "/kb?" + urlencode({"tab": "dss", "native": ident})
        entries.append(f"<article class='card'><h2>{esc(item['title'])}</h2>"
                       f"<p>{baseline['bus_count']} 个母线 · {baseline['phase_node_count']} 个相节点</p>"
                       f"{link('查看潮流与原始文件', target)}</article>")
    return (
        "<details class='card'><summary>导入 OpenDSS 模型</summary>"
        "<form id='dss-import'><label>模型名称 <input name='title' required maxlength='85'></label>"
        "<label>DSS 文件 <input name='scripts' type='file' accept='.dss,.DSS,text/plain' multiple required></label>"
        "<label>入口脚本 <select name='entry' required><option value=''>选择入口脚本</option></select></label>"
        "<p>把入口和它引用的 DSS 文件一起选入。仅执行基准快照潮流。</p>"
        "<button class='primary'>导入并复算</button><span role='status'></span></form></details><br>"
        f"<div class='grid'>{''.join(entries)}</div><script src='/dss-library.js'></script>"
    )



def library_page(query: dict) -> bytes:
    tab = query.get("tab", ["overview"])[0]
    parent = "database" if tab in ("builtin", "network", "dss") else tab
    nav = "<nav aria-label='资料分类'>" + "".join(
        link(label, "/kb?tab=" + key, active=parent == key)
        for key, label in (("overview", "概览"), ("knowledge", "知识库"), ("database", "数据库"))) + "</nav>"
    if tab == "knowledge":
        return page("知识库", nav + knowledge_section(query.get("q", [""])[0], query.get("category", [""])[0]))
    packaged = builtin_cases()
    models = {name: model for name, model in model_dirs().items() if name not in packaged}
    if parent == "database":
        nav += "<nav aria-label='数据库分类'>" + link("内置算例", "/kb?tab=builtin", active=tab in ("database", "builtin")) + link(
            "网络模型", "/kb?tab=network", active=tab == "network") + link(
            "OpenDSS 模型", "/kb?tab=dss", active=tab == "dss") + "</nav>"
        if tab == "dss":
            return page("OpenDSS 模型", nav + dss_section(query.get("native", [""])[0]))
        name = query.get("model", [""])[0]
        if tab == "network":
            model = models.get(name)
            body = f"<h2>{esc(model.name)}</h2>{render_model_files(model)}" if model else network_section(models)
        else:
            body = builtin_section(packaged, name)
        return page("数据库", nav + body)
    docs, _ = knowledge_counts()
    body = (f"<div class='grid'><article class='card'><h2>知识库</h2><p>{docs} 篇文档</p>"
            f"{link('打开知识库', '/kb?tab=knowledge', primary=True)}</article>"
            f"<article class='card'><h2>数据库</h2><p>{len(packaged)} 个内置算例 · {len(models)} 个网络模型</p>"
            f"{link('打开数据库', '/kb?tab=database', primary=True)}</article></div>")
    return page("库", nav + body)


RUN_BUILTIN_SCRIPT = """
const form = document.querySelector('#run-builtin');
form.addEventListener('submit', async event => {
  event.preventDefault();
  const button = form.querySelector('button');
  const status = form.querySelector('[role="status"]');
  button.disabled = true;
  status.textContent = '正在进行离线恢复分析…';
  try {
    const response = await fetch('/run-builtin', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({model: form.elements.caseName.value}),
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error);
    location.assign('/tasks?run=' + encodeURIComponent(result.run_id));
  } catch (error) {
    status.textContent = error.message;
    button.disabled = false;
  }
});
"""


def workflow_page(query: dict) -> bytes:
    stages = workflow.workflow_description()["stages"]
    models = model_dirs()
    model_id = query.get("model", [""])[0]
    options = "".join(f"<option value='{esc(name)}' {'selected' if name == model_id else ''}>"
                      f"{esc(name)}</option>" for name in models)
    model = models.get(model_id)
    results = ""
    if model:
        report = workflow.validation_result(model)
        issues = "".join(f"<li><strong>{esc(item['field'])}</strong> · {esc(item['detail'])}</li>"
                         for item in report["issues"])
        run_form = ""
        if report["status"] == "ready" and builtin_cases().get(model_id) == model:
            run_form = (f"<form id='run-builtin' class='actions'><input type='hidden' name='caseName' value='{esc(model_id)}'>"
                        "<button class='primary'>运行离线恢复分析</button><span role='status'></span></form>"
                        f"<script>{RUN_BUILTIN_SCRIPT}</script>")
        outcome = (f"<p>需要补充或修正的项目</p><ul>{issues}</ul>" if issues else
                   "<p>断面、故障边界和输入通过预检。"
                   + ("" if run_form else "可以在对话里提交本模型的离线恢复分析。") + "</p>")
        editor_url = "/task-form?" + urlencode({"model": model_id})
        results = (f"<article class='card'><h2>预检结果</h2>{outcome}"
                   f"{link('编辑恢复任务', editor_url)}{run_form}</article>")
    guide = "".join(f"<article class='card'><h2>{idx}. {esc(stage['name'])}</h2></article>"
                    for idx, stage in enumerate(stages, 1))
    chooser = ("<form class='actions' action='/workflow'><label>网络模型 "
               f"<select name='model' required><option value=''>选择网络模型或内置算例</option>{options}</select>"
               "</label><button class='primary'>运行预检</button></form>") if models else (
        link("导入输入包", "/kb?tab=network", primary=True))
    return page("恢复业务流程", f"<p>{esc(workflow.SCOPE)}</p>{chooser}{results}"
                f"{link('查看五份输入文件的字段', '/workflow/schema')}<br><div class='grid'>{guide}</div>"
                "<p>输入包包含 task.json、case.json、snapshot.json、fault.json、rules.json。"
                "专业复核与现场授权分别管理。</p>")


def task_form(query: dict) -> bytes:
    name = query.get("model", [""])[0]
    model = model_dirs().get(name)
    back = "/workflow?" + urlencode({"model": name})
    if model is None:
        return page("恢复任务表单", link("选择网络模型", "/workflow"))
    bundle, _ = read_bundle(model)
    if bundle is None:
        return page("恢复任务表单", link("返回业务预检", back) + empty("该模型缺少可编辑的五份恢复输入"))
    task, snap, fault, policy = bundle.task, bundle.snapshot, bundle.fault, bundle.policy

    def field(label: str, field_name: str, value: object, *, boundary=False, required=True) -> str:
        flags = (" required" if required else "") + (" data-boundary" if boundary else "")
        return f"<label>{esc(label)} <input name='{field_name}' value='{esc(value)}'{flags}></label>"

    def checkbox(label: str, field_name: str, checked: bool, value: str = "yes") -> str:
        return f"<label><input type='checkbox' name='{field_name}' value='{esc(value)}' {'checked' if checked else ''}> {esc(label)}</label>"

    labels = {"OPEN": "断开", "CLOSED": "闭合", "UNKNOWN": "未知"}
    selected_fault = "".join(f"<option value='{esc(key)}' {'selected' if key == fault.branch else ''}>"
                             f"{esc(key)} · {esc(branch.from_bus)} → {esc(branch.to_bus)}</option>"
                             for key, branch in bundle.branches.items())
    positions = []
    for key, branch in bundle.branches.items():
        raw = snap.branches.get(key, "UNKNOWN")
        state = ("CLOSED" if raw else "OPEN") if isinstance(raw, bool) else raw
        label = f"{key} · {branch.from_bus} → {branch.to_bus}"
        options = "".join(f"<option value='{option}' {'selected' if option == state else ''}>{text}</option>"
                          for option, text in labels.items())
        positions.append(f"<label data-switch data-label='{esc(label)}'>{esc(label)} "
                         f"<select data-branch='{esc(key)}' data-boundary>{options}</select></label>")
    targets = set(task.target_load_ids)
    loads = "".join(f"<div data-load data-label='{esc(load.id + ' ' + load.bus)}' class='study-row'>"
                    f"<span>{esc(load.id)} · {esc(load.bus)} · {load.p_kw:g} kW</span>"
                    f"{checkbox('恢复目标', 'target_load_ids', load.id in targets, load.id)}"
                    f"{checkbox('重要负荷', 'essential_load_ids', load.essential, load.id)}</div>"
                    for load in bundle.grid.loads)
    checks = "".join(checkbox(label, "required_checks", key in task.required_checks, key)
                     for key, label in (("protection", "保护"), ("synchronism", "同期"), ("dynamics", "动态")))
    switches = "".join(checkbox(tie.id, "allowed_ties", tie.id in policy.allowed_ties, tie.id)
                       for tie in bundle.grid.ties)
    timing = "".join(field(label, key, value.isoformat()) for label, key, value in (
        ("断面观测时刻", "observed_at", snap.observed_at), ("收到断面时刻", "received_at", snap.received_at),
        ("研究开始", "start", task.horizon.start), ("研究结束", "end", task.horizon.end),
        ("许可有效至", "permission_valid_until", fault.permission_valid_until),
    ))
    confirmations = (checkbox("已核对本次断面设备位置", "snapshot_verified", False)
                     + checkbox("故障已确认", "fault_confirmed", fault.confirmed)
                     + checkbox("故障隔离已确认", "isolation_confirmed", fault.isolation_confirmed)
                     + checkbox("接地状态已确认", "grounding_confirmed", fault.grounding_confirmed))
    body = (
        f"<nav>{link('返回业务预检', back)}</nav><p>输入模型 {esc(name)}</p>"
        f"<form id='study-form' class='study-form'><input type='hidden' name='model' value='{esc(name)}'>"
        f"<fieldset><legend>任务与故障边界</legend><div class='study-grid'>"
        f"{field('任务名称', 'study_name', bundle.grid.name)}"
        f"<label>故障支路 <select name='fault_branch' data-boundary required>{selected_fault}</select></label>"
        f"{field('必须断开的其他支路', 'must_open', ', '.join(k for k in fault.must_open if k != fault.branch), boundary=True, required=False)}"
        f"{field('禁止送电母线', 'forbidden_buses', ', '.join(fault.forbidden_buses), boundary=True, required=False)}"
        f"{field('断面来源', 'source_ref', snap.source_ref)}{field('许可或演练证据编号', 'permission_ref', fault.permission_ref)}"
        f"{timing}</div><div class='actions'>{confirmations}</div></fieldset>"
        f"<details class='card'><summary>开关状态（{len(positions)}）</summary>"
        f"<label>筛选设备 <input type='search' data-filter='[data-switch]'></label>"
        f"<div class='study-scroll'>{''.join(positions)}</div></details>"
        f"<details class='card' open><summary>恢复目标与重要负荷（{len(bundle.grid.loads)}）</summary>"
        f"<p class='muted'>恢复目标留空时比较所有失电负荷。</p>"
        f"<label>筛选负荷 <input type='search' data-filter='[data-load]'></label>"
        f"<div class='study-scroll'>{loads}</div></details>"
        f"<fieldset><legend>候选范围与专项校核</legend>"
        f"<div class='actions'>{switches}</div><div class='actions'>{checks}</div>"
        f"<div class='study-grid'><label>通过校核的候选数量 <input name='max_candidates' type='number' required min='1' max='20' value='{task.budgets.max_candidates}'></label>"
        f"<label>计算预算（秒） <input name='solve_time_s' type='number' required min='1' max='60' value='{task.budgets.solve_time_s}'></label></div></fieldset>"
        "<div class='actions'><button class='primary' type='submit' value='validate'>运行预检</button>"
        "<button type='submit' value='run' disabled>提交恢复分析</button></div>"
        "<div id='study-status' role='status' aria-live='polite'></div></form>"
        "<script src='/study-form.js'></script>"
    )
    return page("恢复任务表单", body)



STAGE_NAMES = dict(workflow.STAGES)
CHECK_NAMES = {"voltage_min": "电压下限", "voltage_max": "电压上限", "thermal": "线路电流",
               "source_p": "电源有功", "source_q": "电源无功", "source_capacity": "电源视在功率",
               "shared_capacity": "共享容量", "convergence": "潮流收敛",
               "protection": "保护", "synchronism": "同期", "dynamics": "动态"}
STATUS_LABELS = {
    "waiting": "待前序完成", "pending_data": "待补资料", "confirmed": "任务条件齐备",
    "frozen": "已冻结", "passed": "通过", "blocked": "阻断", "ran": "已运行",
    "awaiting_professional": "待专业复核", "new_observation": "已引入新观测",
    "review_pending": "待专业复核", "checks_unresolved": "存在校核失败或缺项",
    "rejected": "校核未通过", "pending_evidence": "待补证据", "isolation_blocked": "隔离门禁阻断",
    "optimal_in_enumerated_scope": "在枚举范围内完成分级优化",
    "no_feasible_candidate_in_screened_scope": "初筛范围内无候选",
    "no_candidate": "暂无可核验候选", "solver_error": "求解异常", "time_limit": "达到时限",
    "pass": "通过", "fail": "失败", "pending": "待判定",
    "accept_for_study": "研究推演可归档", "needs_revision": "退回补证或重算",
}


def show_status(value: str) -> str:
    return STATUS_LABELS.get(value, value)


REVIEW_SCRIPT = """
const review = document.querySelector('#review-note');
if (review) review.addEventListener('submit', async event => {
  event.preventDefault();
  const status = document.querySelector('#review-message');
  const button = review.querySelector('button');
  button.disabled = true;
  try {
    const response = await fetch('/record-review', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body:JSON.stringify(Object.fromEntries(new FormData(review)))
    });
    const value = await response.json();
    if (!response.ok) throw new Error(value.error);
    location.reload();
  } catch(error) {
    button.disabled = false;
    status.textContent = error.message;
  }
});
"""


def render_workflow_result(result: dict, requested_candidate: str) -> str:
    run_id = result["run_id"]
    stages = "".join(f"<li>{esc(STAGE_NAMES.get(stage, stage))} · {esc(show_status(status))}</li>"
                     for stage, status in result["stages"].items())
    rows = []
    candidates = result["candidates"]
    preferred = next((row for row in candidates if row["status"] == "review_pending"), candidates[0] if candidates else None)
    candidate = next((item for item in candidates if item["id"] == requested_candidate), preferred)
    for option in candidates:
        href = "/tasks?" + urlencode({"run": run_id, "candidate": option["id"]})
        energy = "待判定" if option["estimated_ens_mwh"] is None else f"{option['estimated_ens_mwh']:.4f}"
        rows.append(f"<tr><td>{link(option['id'], href)}</td><td>{esc(option['tie'])}</td>"
                    f"<td>{esc(option['essential_kw'])}</td><td>{esc(option['restored_kw'])}</td>"
                    f"<td>{option['checked_states']}/{option['required_states']}</td><td>{energy}</td>"
                    f"<td>{esc(show_status(option['status']))}</td></tr>")
    summary = (f"<h2>{esc(result['case'])}</h2><p>{esc(show_status(result['status']))} · "
               f"断面 {esc(result['snapshot_id'])} · 规则 {esc(result['policy_id'])} · 结果版本 {result['result_version']}</p>"
               f"<details class='card'><summary>业务阶段与输入指纹</summary><ol>{stages}</ol>"
               f"<p>断面来源 {esc(result.get('source_ref'))} · {esc(result.get('observed_at'))}</p>"
               f"<p>输入指纹 {esc(result['fingerprint'])}</p></details>")
    issues = [f"{row['field']}：{row['detail']}" for row in result.get("issues", [])]
    issues.extend(f"{row['tie']}：{row['reason']}" for row in result.get("screened_out", []))
    if issues:
        summary += "<details class='card'><summary>阻断和初筛原因</summary><ul>" + "".join(
            f"<li>{esc(row)}</li>" for row in issues) + "</ul></details>"
    search = result.get("candidate_search")
    if search:
        summary += (f"<p>已校核 {search['checked']} 个候选 · 通过 {search['passed']} 个 · "
                    f"尚未校核 {search['remaining']} 个</p>")
    replay_link = "/topology-replay?" + urlencode({"run": run_id, "candidate": candidate["id"] if candidate else ""})
    summary += "<nav>" + link("馈线图与状态回放", replay_link, primary=True) + "</nav>"
    if not candidate:
        return summary + empty("本运行没有进入校核的候选")
    body = ("<h2>候选比选</h2><table><tr><th>方案</th><th>联络</th><th>重要负荷 kW</th><th>总恢复 kW</th>"
            "<th>校核覆盖</th><th>预计 ENS MWh</th><th>结论</th></tr>" + "".join(rows) + "</table>")
    selected_id = candidate["id"]
    actions = workflow.query(RUNS, run_id, "actions", candidate=selected_id)["rows"]
    checks = workflow.query(RUNS, run_id, "checks", candidate=selected_id, limit=120)["rows"]
    loads = workflow.query(RUNS, run_id, "load_service", candidate=selected_id, limit=120)["rows"]
    body += f"<h2>方案 {esc(selected_id)} 的动作轨迹</h2><ol>" + "".join(
        f"<li>{'等待' if step['action_type']=='wait' else '离线合闸推演'} {esc(step['target_id'])} · "
        f"{step['when_s']:g} s · {esc(step['before_state'])} → {esc(step['after_state'])}</li>" for step in actions) + "</ol>"
    body += ("<details class='card'><summary>逐状态证据（页面前 120 条）</summary><table>"
             "<tr><th>状态</th><th>对象</th><th>检查</th><th>相 / 端子</th><th>数值</th><th>限值</th><th>结论</th><th>引用</th></tr>" +
             "".join(f"<tr><td>{esc(row['state_id'])}</td><td>{esc(row['object'])}</td>"
                     f"<td>{esc(CHECK_NAMES.get(row['check'],row['check']))}</td>"
                     f"<td>{esc(row['phase'])} / {esc(row['terminal'])}</td>"
                     f"<td>{format_quantity(row['value'])} {esc(row['unit'])}</td><td>{format_quantity(row['limit'])}</td>"
                     f"<td>{esc(show_status(row['verdict']))}</td><td>{esc(row['evidence_ref'])}</td></tr>"
                     for row in checks) + "</table></details>")
    body += "<details class='card'><summary>负荷服务与未恢复原因（页面前 120 条）</summary><ul>" + "".join(
        f"<li>{esc(row['load_id'])} · 计划已供 {format_quantity(row['planned_served_kw'])} kW / "
        f"需求 {format_quantity(row['demand_kw'])} kW · {esc(row['unserved_reason'] or row['source_id'])}</li>"
        for row in loads) + "</ul></details>"
    opinions = [entry for entry in workflow.reviews_for(RUNS, run_id) if entry["candidate_id"] == selected_id]
    body += "<h2>复核记录</h2>" + ("".join(f"<article class='card'><h2>{esc(row['reviewer'])} · "
              f"{esc(show_status(row['assessment']))}</h2><p>{esc(row['opinion'])}</p>"
              f"<p class='muted'>凭证 {esc(row['reference'])} · {esc(row['recorded_at'])}</p></article>" for row in opinions)
              if opinions else empty("暂无已登记的专业复核意见"))
    if candidate["status"] == "review_pending":
        body += f"""<details class='card'><summary>登记本地复核意见</summary>
<form id='review-note'>
<input type='hidden' name='run_id' value='{esc(run_id)}'>
<input type='hidden' name='candidate_id' value='{esc(selected_id)}'>
<label>复核人 <input name='reviewer' required maxlength='80'></label>
<label>参考凭证 <input name='reference' required maxlength='160'></label>
<label>结论 <select name='assessment'><option value='accept_for_study'>研究推演可归档</option>
<option value='needs_revision'>退回补证或重算</option></select></label>
<label>意见 <input name='opinion' required maxlength='1000'></label>
<button class='primary'>保存复核记录</button><span id='review-message' role='status'></span>
</form></details><script>{REVIEW_SCRIPT}</script>"""
    return summary + body


def format_quantity(value: float | None) -> str:
    return "待判定" if value is None else f"{value:.5g}"


def topology_page(query: dict) -> bytes:
    run_id = query.get("run", [""])[0]
    candidate = query.get("candidate", [""])[0]
    back = "/tasks?" + urlencode({"run": run_id, "candidate": candidate})
    keys = (("原已供电", "#6686b8"), ("新增带电", "#33a779"), ("失电或断开", "#788087"),
            ("故障或禁送", "#d35a75"), ("电气越限", "#d98635"))
    legend = "".join(f"<span class='graph-key' style='--key:{color}'>{label}</span>" for label, color in keys)
    body = (
        f"<nav>{link('返回运行结果', back)}</nav><div id='replay' data-run='{esc(run_id)}' data-candidate='{esc(candidate)}'>"
        "<div class='actions'><label>候选方案 <select id='replay-candidate'></select></label>"
        "<label>回放状态 <select id='replay-state'></select></label><button data-next-state>下一状态</button>"
        "<label>定位设备 <select id='replay-device'><option value=''>选择母线或支路</option></select></label>"
        "<button data-zoom-in>放大</button><button data-zoom-out>缩小</button><button data-zoom-reset>全图</button></div>"
        f"<p class='graph-legend'>{legend}</p><p id='replay-status' role='status'>正在读取冻结网络…</p>"
        "<div class='feeder-frame'><svg id='feeder-graph' aria-label='配电馈线拓扑图' role='img'></svg></div>"
        "<article id='replay-evidence' class='card evidence-panel' aria-live='polite'></article></div>"
        "<script src='/topology-replay.js'></script>"
    )
    return page("馈线图与状态回放", body)


def tasks_page(query: dict) -> bytes:
    runs = {}
    if RUNS.is_dir():
        for path in sorted(RUNS.iterdir(), key=lambda item: item.stat().st_mtime, reverse=True)[:40]:
            try:
                runs[path.name] = (path.stat().st_mtime, json.loads((path / "result.json").read_text(encoding="utf-8")))
            except (OSError, ValueError):
                continue
    rows = []
    for name, (mtime, result) in runs.items():
        href = "/tasks?" + urlencode({"run": name})
        rows.append(f"<tr><td>{datetime.fromtimestamp(mtime):%m-%d %H:%M}</td>"
                    f"<td>{esc(result.get('case'))}</td><td>{esc(result.get('fault'))}</td>"
                    f"<td>{len(result.get('candidates', []))}</td><td>{link('分析结果', href)}</td></tr>")
    selected = runs.get(query.get("run", [""])[0])
    if selected:
        _, result = selected
        if result.get("manifest"):
            return page("任务与结果", link("返回任务", "/tasks") + render_workflow_result(
                result, query.get("candidate", [""])[0]))
        candidates = "".join(
            f"<tr><td>{esc(candidate.get('id'))}</td><td>{esc(candidate.get('tie'))}</td>"
            f"<td>{esc(candidate.get('restored_kw'))}</td><td>{esc(candidate.get('screening'))}</td></tr>"
            for candidate in result.get("candidates", []))
        body = (f"{link('返回任务', '/tasks')}<h2>{esc(result.get('case'))}</h2>"
                f"<p>故障支路 {esc(result.get('fault'))}</p>"
                "<table><tr><th>方案</th><th>联络线</th><th>恢复负荷（kW）</th><th>筛查结果</th></tr>"
                f"{candidates}</table>")
    else:
        body = ("<table><tr><th>时间</th><th>模型</th><th>故障支路</th><th>候选</th><th>结果</th></tr>"
                + "".join(rows) + "</table>") if rows else empty("暂无任务。导入网络模型后，可在对话中发起恢复分析")
    return page("任务与结果", link("恢复业务流程与预检", "/workflow", primary=True) + body)


def skills_page() -> bytes:
    return page("技能", "<div class='grid'>" + "".join(
        f"<article class='card'><h2>{title}</h2><p>{detail}</p></article>" for title, detail in (
            ("故障隔离", "检查故障支路、反送路径和必须保持断开的设备。"),
            ("失电范围识别", "按电源可达性识别失电母线。"),
            ("联络候选与容量粗筛", "枚举联络转供方案并估算电流。"),
            ("知识库检索", "查找本机恢复分析资料及原文片段。"),
        )) + "</div>")


def plugins_page() -> bytes:
    return page("插件", "<h2>恢复分析工具</h2><div class='grid'>" + "".join(
        f"<article class='card'><h2>{esc(tool['name'])}</h2><p>{esc(tool['description'])}</p></article>"
        for tool in TOOLS) + "</div>")


def more_page() -> bytes:
    return page("更多", "<nav aria-label='常用入口'>" + "".join(
        link(label, target) for label, target in (
            ("资料库", "/kb"), ("网络模型", "/kb?tab=network"), ("历史任务", "/tasks"), ("恢复业务流程", "/workflow"),
            ("恢复分析工具", "/plugins"), ("技能说明", "/skills"),
        )) + "</nav>")


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_args):
        pass

    def respond(self, status: int, body: bytes, content_type: str, *, filename: str = "",
                allow_origin: str = "") -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type + "; charset=utf-8")
        if allow_origin:
            self.send_header("Access-Control-Allow-Origin", allow_origin)
            self.send_header("Vary", "Origin")
        if filename:
            self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlparse(self.path)
        query = parse_qs(url.query)
        if url.path == "/dss-library.js":
            self.respond(200, (HERE / "dss-library.js").read_bytes(), "text/javascript")
            return
        if url.path == "/native-dss-file":
            filename = query.get("file", [""])[0]
            try:
                _, files = dss_library.package(DSS_MODELS, query.get("key", [""])[0])
                text = files[filename]
                self.respond(200, text.encode("utf-8"), "text/plain", filename=filename)
            except (OSError, ValueError, KeyError):
                self.respond(404, "未找到原生模型文件".encode("utf-8"), "text/plain")
            return
        if url.path == "/topology-replay":
            self.respond(200, topology_page(query), "text/html")
            return
        if url.path == "/topology-replay.js":
            self.respond(200, (HERE / "topology-replay.js").read_bytes(), "text/javascript")
            return
        if url.path in ("/run-topology-data", "/topology-evidence"):
            run_id = query.get("run", [""])[0]
            candidate = query.get("candidate", [""])[0]
            try:
                payload = replay.graph(RUNS, run_id, candidate) if url.path == "/run-topology-data" else replay.device_evidence(
                    RUNS, run_id, candidate, query.get("state", [""])[0], query.get("object", [""])[0],
                    query.get("kind", [""])[0])
                code = 200
            except (OSError, ValueError, KeyError) as error:
                payload, code = {"error": str(error)}, 400
            self.respond(code, json.dumps(payload, ensure_ascii=False, allow_nan=False).encode("utf-8"), "application/json")
            return
        if url.path == "/study-form.js":
            self.respond(200, (HERE / "study-form.js").read_bytes(), "text/javascript")
            return
        if url.path == "/task-form":
            self.respond(200, task_form(query), "text/html")
            return
        if url.path == "/workflow/schema":
            self.respond(200, json.dumps(input_schema(), ensure_ascii=False, indent=2).encode("utf-8"), "application/json")
            return
        if url.path == "/builtin-models":
            origin = self.headers.get("Origin", "")
            if origin and origin not in DESKTOP_ORIGINS:
                self.respond(403, b"{}", "application/json")
                return
            names = list(builtin_cases())
            self.respond(200, json.dumps({"models": names}, ensure_ascii=False).encode("utf-8"),
                         "application/json", allow_origin=origin)
            return
        if url.path == "/builtin-dss":
            model = builtin_cases().get(query.get("model", [""])[0])
            file = native_files(model).get(query.get("file", [""])[0]) if model else None
            if file:
                try:
                    body = file.read_bytes()
                except OSError:
                    self.respond(404, "文件暂不可用".encode("utf-8"), "text/plain")
                    return
                self.respond(200, body, "text/plain", filename=file.name)
            else:
                self.respond(404, "未找到原生文件".encode("utf-8"), "text/plain")
            return
        if url.path == "/health":
            self.respond(200, b"restore-workbench", "text/plain")
            return
        routes = {"/kb": lambda: library_page(query), "/tasks": lambda: tasks_page(query),
                  "/plugins": plugins_page, "/skills": skills_page, "/more": more_page, "/workflow": lambda: workflow_page(query)}
        handler = routes.get(url.path)
        if handler:
            self.respond(200, handler(), "text/html")
        else:
            self.respond(404, page("页面未找到", link("返回资料库", "/kb")), "text/html")

    def do_POST(self):
        host = f"127.0.0.1:{self.server.server_port}"
        if (self.path not in {"/import-model", "/record-review", "/run-builtin", "/study-task",
                              "/import-dss", "/recompute-dss", "/convert-dss"} or self.headers.get("Host") != host
                or self.headers.get("Origin") != "http://" + host
                or self.headers.get_content_type() != "application/json"):
            self.respond(403, b"{}", "application/json")
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= MAX_UPLOAD:
                raise ValueError("模型文件总大小必须在 8 MB 以内")
            payload = json.loads(self.rfile.read(size))
            if self.path == "/import-model":
                import_model(payload)
                result = {"imported": True}
            elif self.path == "/import-dss":
                result = {"key": dss_library.import_dss(DSS_MODELS, payload)}
            elif self.path == "/recompute-dss":
                result = dss_library.recompute(DSS_MODELS, payload["key"])
            elif self.path == "/convert-dss":
                result = {"model": dss_library.convert_recovery(DSS_MODELS, payload["key"], CASES, payload)}
            elif self.path == "/study-task":
                model = model_dirs().get(payload.get("model"))
                if model is None:
                    raise ValueError("请选择有效的网络模型")
                report = study.submit_study(model, payload, RUNS)
                result = {"run_id": report["run_id"]} if report.get("run_id") else report
            elif self.path == "/run-builtin":
                model = builtin_cases().get(payload.get("model"))
                if model is None:
                    raise ValueError("请选择有效的内置算例")
                run = workflow.analyze(model, RUNS)
                if not run.get("run_id"):
                    details = "；".join(item["detail"] for item in run["issues"])
                    raise ValueError(details or "本次分析未生成归档")
                result = {"run_id": run["run_id"]}
            else:
                result = workflow.record_review(RUNS, payload)
            status = 201
        except ValueError as error:
            status, result = 400, {"error": str(error)}
        except (AttributeError, KeyError, TypeError, OSError):
            status, result = 400, {"error": "无法导入，请检查文件格式和模型名称"}
        self.respond(status, json.dumps(result, ensure_ascii=False).encode("utf-8"), "application/json")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8811)
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.port), Handler) as server:
        server.serve_forever()


if __name__ == "__main__":
    main()
