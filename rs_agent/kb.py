# -*- coding: utf-8 -*-
"""本地知识库：文档入库、中文二元组倒排、BM25 检索。

设计口径：
* 不依赖 embedding 模型——本机只有对话模型，没有向量模型；
* 中文按「字符二元组」建索引，无需分词器；
* 检索结果带来源（文件名 + 段落号），供回答时标注，不允许把知识库里的
  示例数字当作本次运行的结论。
"""
from __future__ import annotations

import hashlib
import re
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parents[1]
KB_DIR = ROOT / "knowledge"
DB_PATH = KB_DIR / "kb.sqlite"

_ASCII = re.compile(r"[A-Za-z0-9_\-]{2,}")
_CJK = re.compile(r"[\u4e00-\u9fff]+")

SCHEMA = """
CREATE TABLE IF NOT EXISTS docs(
  id INTEGER PRIMARY KEY,
  path TEXT UNIQUE,
  title TEXT,
  sha TEXT,
  added_at TEXT,
  nchunks INTEGER
);
CREATE TABLE IF NOT EXISTS chunks(
  id INTEGER PRIMARY KEY,
  doc_id INTEGER NOT NULL,
  seq INTEGER NOT NULL,
  text TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS postings(
  term TEXT NOT NULL,
  chunk_id INTEGER NOT NULL,
  tf INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_postings_term ON postings(term);
CREATE INDEX IF NOT EXISTS idx_chunks_doc ON chunks(doc_id);
"""


def _connect() -> sqlite3.Connection:
    KB_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(SCHEMA)
    return conn


def _terms(text: str) -> list[str]:
    """中文二元组 + 英文/数字词。"""
    out: list[str] = []
    for run in _CJK.findall(text):
        if len(run) == 1:
            out.append(run)
        for i in range(len(run) - 1):
            out.append(run[i:i + 2])
    out.extend(w.lower() for w in _ASCII.findall(text))
    return out


def extract_text(path: Path) -> str:
    """按扩展名抽取纯文本。"""
    suffix = path.suffix.lower()
    if suffix in (".txt", ".md", ".csv"):
        return path.read_text(encoding="utf-8", errors="ignore")
    if suffix == ".docx":
        import docx

        d = docx.Document(str(path))
        parts = [p.text for p in d.paragraphs if p.text.strip()]
        for t in d.tables:
            for row in t.rows:
                cells = [c.text.strip() for c in row.cells]
                if any(cells):
                    parts.append(" | ".join(cells))
        return "\n".join(parts)
    if suffix == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError as exc:  # pragma: no cover
            raise RuntimeError("未安装 pypdf，暂不能解析 PDF") from exc
        reader = PdfReader(str(path))
        return "\n".join((page.extract_text() or "") for page in reader.pages)
    raise RuntimeError("不支持的文件类型：%s" % suffix)


def _chunks(text: str, size: int = 480, overlap: int = 80) -> list[str]:
    paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    if not paras:
        paras = [text.strip()] if text.strip() else []
    out: list[str] = []
    buf = ""
    for p in paras:
        if len(buf) + len(p) + 1 <= size:
            buf = (buf + "\n" + p).strip()
        else:
            if buf:
                out.append(buf)
            while len(p) > size:
                out.append(p[:size])
                p = p[size - overlap:]
            buf = p
    if buf:
        out.append(buf)
    return out


def add_document(path: str | Path) -> dict:
    """入库一个文档；同路径重复导入时先删除旧版本。"""
    path = Path(path).resolve()
    if not path.is_file():
        raise FileNotFoundError(str(path))
    text = extract_text(path)
    if not text.strip():
        raise RuntimeError("文档没有可提取的文本：%s" % path.name)
    sha = hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]
    chunks = _chunks(text)

    conn = _connect()
    try:
        old = conn.execute("SELECT id FROM docs WHERE path=?", (str(path),)).fetchone()
        if old:
            conn.execute("DELETE FROM postings WHERE chunk_id IN (SELECT id FROM chunks WHERE doc_id=?)", (old[0],))
            conn.execute("DELETE FROM chunks WHERE doc_id=?", (old[0],))
            conn.execute("DELETE FROM docs WHERE id=?", (old[0],))
        cur = conn.execute(
            "INSERT INTO docs(path,title,sha,added_at,nchunks) VALUES(?,?,?,?,?)",
            (str(path), path.name, sha, datetime.now().isoformat(timespec="seconds"), len(chunks)))
        doc_id = cur.lastrowid
        for seq, ch in enumerate(chunks):
            c = conn.execute("INSERT INTO chunks(doc_id,seq,text) VALUES(?,?,?)", (doc_id, seq, ch))
            cid = c.lastrowid
            counts: dict[str, int] = {}
            for t in _terms(ch):
                counts[t] = counts.get(t, 0) + 1
            conn.executemany("INSERT INTO postings(term,chunk_id,tf) VALUES(?,?,?)",
                             [(t, cid, n) for t, n in counts.items()])
        conn.commit()
        return {"doc_id": doc_id, "title": path.name, "chunks": len(chunks), "chars": len(text)}
    finally:
        conn.close()


def list_docs() -> list[dict]:
    if not DB_PATH.exists():
        return []
    conn = _connect()
    try:
        rows = conn.execute("SELECT id,title,nchunks,added_at,path FROM docs ORDER BY id").fetchall()
        return [{"id": r[0], "title": r[1], "chunks": r[2], "added_at": r[3], "path": r[4]} for r in rows]
    finally:
        conn.close()


def delete_doc(doc_id: int) -> bool:
    conn = _connect()
    try:
        row = conn.execute("SELECT id FROM docs WHERE id=?", (doc_id,)).fetchone()
        if not row:
            return False
        conn.execute("DELETE FROM postings WHERE chunk_id IN (SELECT id FROM chunks WHERE doc_id=?)", (doc_id,))
        conn.execute("DELETE FROM chunks WHERE doc_id=?", (doc_id,))
        conn.execute("DELETE FROM docs WHERE id=?", (doc_id,))
        conn.commit()
        return True
    finally:
        conn.close()


def search(query: str, k: int = 5, doc_ids: list[int] | None = None) -> list[dict]:
    """BM25 检索；doc_ids 非空时只在这些文档内检索。"""
    if not DB_PATH.exists():
        return []
    terms = _terms(query)
    if not terms:
        return []
    conn = _connect()
    try:
        total = conn.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
        if not total:
            return []
        # 每个词的文档频率与倒排
        placeholders = ",".join("?" * len(terms))
        sql = "SELECT term, chunk_id, tf FROM postings WHERE term IN (%s)" % placeholders
        args: list = list(terms)
        if doc_ids:
            sql += " AND chunk_id IN (SELECT id FROM chunks WHERE doc_id IN (%s))" % ",".join("?" * len(doc_ids))
            args += list(doc_ids)
        rows = conn.execute(sql, args).fetchall()
        if not rows:
            return []
        df: dict[str, int] = {}
        postings: dict[int, dict[str, int]] = {}
        for term, cid, tf in rows:
            df[term] = df.get(term, 0) + 1
            postings.setdefault(cid, {})[term] = tf

        lens = dict(conn.execute("SELECT id, LENGTH(text) FROM chunks").fetchall())
        avg = sum(lens.values()) / max(1, len(lens))
        k1, b = 1.2, 0.75
        scored = []
        for cid, tfs in postings.items():
            s = 0.0
            for term, tf in tfs.items():
                idf = ((total - df.get(term, 0) + 0.5) / (df.get(term, 0) + 0.5))
                idf = max(0.0001, __import__("math").log(1 + idf))
                dl = lens.get(cid, 0) or 1
                s += idf * (tf * (k1 + 1)) / (tf + k1 * (1 - b + b * dl / avg))
            scored.append((s, cid))
        scored.sort(reverse=True)

        out = []
        for score, cid in scored[:k]:
            row = conn.execute(
                "SELECT c.text, c.seq, d.title, d.id FROM chunks c JOIN docs d ON d.id=c.doc_id WHERE c.id=?",
                (cid,)).fetchone()
            if row:
                out.append({"text": row[0], "seq": row[1], "title": row[2], "doc_id": row[3],
                            "score": round(score, 3)})
        return out
    finally:
        conn.close()


def build_context(query: str, k: int = 4, max_chars: int = 1400,
                  doc_ids: list[int] | None = None) -> str:
    """把检索结果压成提示词片段。"""
    hits = search(query, k, doc_ids)
    if not hits:
        return ""
    parts = []
    used = 0
    for i, h in enumerate(hits, 1):
        snippet = h["text"].strip().replace("\n", " ")
        if used + len(snippet) > max_chars:
            snippet = snippet[: max(0, max_chars - used)]
        if not snippet:
            break
        parts.append("[资料%d·%s 第%d段] %s" % (i, h["title"], h["seq"] + 1, snippet))
        used += len(snippet)
        if used >= max_chars:
            break
    return "\n".join(parts)


def stats() -> dict:
    if not DB_PATH.exists():
        return {"docs": 0, "chunks": 0, "ready": False}
    conn = _connect()
    try:
        d = conn.execute("SELECT COUNT(*) FROM docs").fetchone()[0]
        c = conn.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
        return {"docs": d, "chunks": c, "ready": d > 0}
    finally:
        conn.close()
