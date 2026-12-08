# -*- coding: utf-8 -*-
"""本地知识库：中文二元组倒排 + BM25，零外部依赖。

用法：
    python tools/kb.py add <文件或目录> [...]
    python tools/kb.py search "配网 转供"
    python tools/kb.py list
    python tools/kb.py stats
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "知识库" / "kb.sqlite"

_ASCII = re.compile(r"[A-Za-z0-9_\-]{2,}")
_CJK = re.compile(r"[\u4e00-\u9fff]+")

SCHEMA = """
CREATE TABLE IF NOT EXISTS docs(
  id INTEGER PRIMARY KEY, path TEXT UNIQUE, title TEXT, sha TEXT,
  added_at TEXT, nchunks INTEGER);
CREATE TABLE IF NOT EXISTS chunks(
  id INTEGER PRIMARY KEY, doc_id INTEGER NOT NULL, seq INTEGER NOT NULL, text TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS postings(
  term TEXT NOT NULL, chunk_id INTEGER NOT NULL, tf INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS idx_postings_term ON postings(term);
CREATE INDEX IF NOT EXISTS idx_chunks_doc ON chunks(doc_id);
"""


def _conn() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB_PATH)
    c.executescript(SCHEMA)
    return c


def terms(text: str) -> list[str]:
    out: list[str] = []
    for run in _CJK.findall(text):
        if len(run) == 1:
            out.append(run)
        for i in range(len(run) - 1):
            out.append(run[i:i + 2])
    out.extend(w.lower() for w in _ASCII.findall(text))
    return out


def extract(path: Path) -> str:
    s = path.suffix.lower()
    if s in (".txt", ".md", ".csv"):
        return path.read_text(encoding="utf-8", errors="ignore")
    if s == ".docx":
        import docx
        d = docx.Document(str(path))
        parts = [p.text for p in d.paragraphs if p.text.strip()]
        for t in d.tables:
            for row in t.rows:
                parts.append(" | ".join(c.text.strip() for c in row.cells))
        return "\n".join(parts)
    if s == ".pdf":
        from pypdf import PdfReader
        return "\n".join((p.extract_text() or "") for p in PdfReader(str(path)).pages)
    raise RuntimeError("不支持的格式：%s" % s)


def chunks(text: str, size: int = 700, overlap: int = 100) -> list[str]:
    paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    if not paras:
        paras = [text.strip()] if text.strip() else []
    out, buf = [], ""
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


def add(path: Path) -> dict:
    path = path.resolve()
    text = extract(path)
    if not text.strip():
        raise RuntimeError("没有提取到文本：%s" % path.name)
    sha = hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]
    cs = chunks(text)
    c = _conn()
    try:
        old = c.execute("SELECT id FROM docs WHERE path=?", (str(path),)).fetchone()
        if old:
            c.execute("DELETE FROM postings WHERE chunk_id IN (SELECT id FROM chunks WHERE doc_id=?)", (old[0],))
            c.execute("DELETE FROM chunks WHERE doc_id=?", (old[0],))
            c.execute("DELETE FROM docs WHERE id=?", (old[0],))
        cur = c.execute("INSERT INTO docs(path,title,sha,added_at,nchunks) VALUES(?,?,?,?,?)",
                        (str(path), path.stem, sha, datetime.now().isoformat(timespec="seconds"), len(cs)))
        did = cur.lastrowid
        for i, ch in enumerate(cs):
            cid = c.execute("INSERT INTO chunks(doc_id,seq,text) VALUES(?,?,?)", (did, i, ch)).lastrowid
            counts: dict[str, int] = {}
            for t in terms(ch):
                counts[t] = counts.get(t, 0) + 1
            c.executemany("INSERT INTO postings(term,chunk_id,tf) VALUES(?,?,?)",
                          [(t, cid, n) for t, n in counts.items()])
        c.commit()
        return {"title": path.stem, "chunks": len(cs), "chars": len(text)}
    finally:
        c.close()


def bibliography() -> dict[str, dict]:
    path = DB_PATH.parent / "恢复来源索引.json"
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def search(q: str, k: int = 5) -> list[dict]:
    if not DB_PATH.exists():
        return []
    ts = list(dict.fromkeys(terms(q)))
    if not ts:
        return []
    c = _conn()
    try:
        total = c.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
        if not total:
            return []
        ph = ",".join("?" * len(ts))
        rows = c.execute("SELECT term,chunk_id,tf FROM postings WHERE term IN (%s)" % ph, ts).fetchall()
        if not rows:
            return []
        df: dict[str, int] = {}
        post: dict[int, dict[str, int]] = {}
        for t, cid, tf in rows:
            df[t] = df.get(t, 0) + 1
            post.setdefault(cid, {})[t] = tf
        lens = dict(c.execute("SELECT id, LENGTH(text) FROM chunks").fetchall())
        avg = sum(lens.values()) / max(1, len(lens))
        k1, b = 1.2, 0.75
        scored = []
        for cid, tfs in post.items():
            s = 0.0
            for t, tf in tfs.items():
                idf = math.log(1 + (total - df[t] + 0.5) / (df[t] + 0.5))
                dl = lens.get(cid, 1) or 1
                s += idf * tf * (k1 + 1) / (tf + k1 * (1 - b + b * dl / avg))
            scored.append((s, cid))
        scored.sort(reverse=True)
        out = []
        metadata = bibliography()
        for s, cid in scored[:k]:
            r = c.execute("SELECT c.text,c.seq,d.title,d.path FROM chunks c JOIN docs d ON d.id=c.doc_id WHERE c.id=?", (cid,)).fetchone()
            if r:
                try:
                    relative = Path(r[3]).resolve().relative_to(DB_PATH.parent.resolve()).as_posix()
                except ValueError:
                    relative = ""
                source = metadata.get(relative, {})
                out.append({"text": r[0], "seq": r[1] + 1, "title": r[2], "score": round(s, 2),
                            **source})
        return out
    finally:
        c.close()


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 1
    cmd = argv[0]
    if cmd == "add":
        for target in argv[1:]:
            p = Path(target)
            files = [x for x in p.rglob("*") if x.is_file()] if p.is_dir() else [p]
            for f in files:
                if f.suffix.lower() not in (".md", ".txt", ".docx", ".pdf"):
                    continue
                try:
                    r = add(f)
                    print("+ %s（%d 段，%d 字）" % (r["title"], r["chunks"], r["chars"]))
                except Exception as exc:
                    print("! %s：%s" % (f.name, exc))
    elif cmd == "search":
        for h in search(" ".join(argv[1:]), 5):
            print("[%s 第%d段] %.2f\n  %s\n" % (h["title"], h["seq"], h["score"], h["text"][:220].replace("\n", " ")))
    elif cmd == "list":
        c = _conn()
        for r in c.execute("SELECT title,nchunks FROM docs ORDER BY id"):
            print("- %s（%d 段）" % (r[0], r[1]))
        c.close()
    elif cmd == "stats":
        c = _conn()
        d = c.execute("SELECT COUNT(*) FROM docs").fetchone()[0]
        ch = c.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
        c.close()
        print("文档 %d 篇 / 片段 %d 个 / 索引 %s" % (d, ch, DB_PATH))
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
