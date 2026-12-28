"""Local browser application for inspecting and comparing reasoning traces."""
from __future__ import annotations

import argparse
import json
import sqlite3
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from .reasoning import analyze_reasoning, compare_reasoning

PAGE = r"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>The Atlas — Reasoning Lab</title><style>
:root{color-scheme:dark;font:15px system-ui;background:#10151c;color:#e8edf3}body{max-width:1120px;margin:32px auto;padding:0 18px}h1{margin-bottom:4px}.muted{color:#9eabb9}section{background:#19222d;border:1px solid #344252;border-radius:12px;padding:18px;margin:16px 0}textarea,input,select{box-sizing:border-box;width:100%;background:#0e151d;color:#e8edf3;border:1px solid #46586b;border-radius:7px;padding:10px;margin:6px 0 12px}textarea{min-height:330px;font:13px ui-monospace,monospace}button{background:#d9e7f7;color:#14202b;border:0;border-radius:7px;padding:10px 15px;font-weight:650;cursor:pointer;margin:4px}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#0e151d;padding:12px;border-radius:8px;max-height:520px;overflow:auto}.cols{display:grid;grid-template-columns:1fr 1fr;gap:14px}.status{color:#9ee6bd}@media(max-width:720px){.cols{grid-template-columns:1fr}}
</style><body><h1>The Atlas <span class="muted">/ Reasoning Lab</span></h1>
<p class="muted">Inspect explicit reasoning artifacts, trace claims to sources, find graph defects, and compare revisions or systems on the same task. Provider-neutral by design.</p>
<section><h2>Analyze a reasoning artifact</h2><p class="muted">Supply sources, premises, inference steps, dependencies, and a conclusion. This analyzes trace structure—not hidden thoughts or semantic truth.</p>
<textarea id="trace">{
  "trace_id": "example-v1",
  "task_id": "same-task-001",
  "model": {"provider": "optional", "name": "optional", "version": "optional"},
  "sources": [{"id": "source-1", "kind": "document", "locator": "example evidence"}],
  "premises": [{"id": "premise-1", "text": "The source states P.", "source_refs": ["source-1"]}],
  "steps": [
    {"id": "step-1", "text": "P supports Q under the stated rule.", "depends_on": ["premise-1"], "source_refs": [], "proposition_key": "Q", "polarity": "affirmed", "confidence": 0.8},
    {"id": "conclusion", "text": "Therefore Q.", "depends_on": ["step-1"], "source_refs": []}
  ],
  "conclusion_id": "conclusion"
}</textarea><button onclick="analyze()">Analyze and save</button><span id="status" class="status"></span><pre id="result">Analysis will appear here.</pre></section>
<div class="cols"><section><h2>Saved traces</h2><button onclick="refresh()">Refresh</button><pre id="traces">No saved traces.</pre></section>
<section><h2>Compare two traces</h2><label>First trace ID</label><input id="left" placeholder="trace database ID"><label>Second trace ID</label><input id="right" placeholder="trace database ID"><button onclick="compare()">Compare structure</button><pre id="comparison">No comparison yet.</pre></section></div>
<script>
const $=id=>document.getElementById(id);
async function api(path,opts={}){const r=await fetch(path,{headers:{"Content-Type":"application/json"},...opts});const x=await r.json();if(!r.ok)throw Error(x.error||r.statusText);return x}
async function analyze(){try{const x=await api("/api/traces",{method:"POST",body:$("trace").value});$("status").textContent=" Saved as "+x.id;$("result").textContent=JSON.stringify(x.analysis,null,2);refresh()}catch(e){$("status").textContent=" "+e.message}}
async function refresh(){try{$("traces").textContent=JSON.stringify(await api("/api/traces"),null,2)}catch(e){$("traces").textContent=e.message}}
async function compare(){try{$("comparison").textContent=JSON.stringify(await api("/api/compare",{method:"POST",body:JSON.stringify({left:$("left").value,right:$("right").value})}),null,2)}catch(e){$("comparison").textContent=e.message}}
refresh();
</script></body></html>"""


def connect(path: str):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("""CREATE TABLE IF NOT EXISTS traces(
        id TEXT PRIMARY KEY, trace_id TEXT, task_id TEXT, model_label TEXT,
        created_utc TEXT DEFAULT CURRENT_TIMESTAMP, trace_json TEXT NOT NULL,
        analysis_json TEXT NOT NULL)""")
    db.commit()
    return db


class Handler(BaseHTTPRequestHandler):
    db_path = "atlas_reasoning.sqlite"

    def send_json(self, status, value):
        body = json.dumps(value, indent=2).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/":
            body = PAGE.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        db = connect(self.db_path)
        try:
            if path == "/api/health":
                return self.send_json(200, {"ok": True, "service": "atlas-reasoning-lab"})
            if path == "/api/traces":
                rows = db.execute("SELECT id,trace_id,task_id,model_label,created_utc FROM traces ORDER BY created_utc DESC").fetchall()
                return self.send_json(200, [dict(row) for row in rows])
            if path.startswith("/api/traces/"):
                row = db.execute("SELECT * FROM traces WHERE id=?", (path.rsplit("/", 1)[-1],)).fetchone()
                if row is None:
                    return self.send_json(404, {"error": "trace not found"})
                return self.send_json(200, {"trace": json.loads(row["trace_json"]), "analysis": json.loads(row["analysis_json"])})
            return self.send_json(404, {"error": "not found"})
        finally:
            db.close()

    def do_POST(self):
        db = connect(self.db_path)
        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length) or b"{}")
            path = urlparse(self.path).path
            if path == "/api/traces":
                analysis = analyze_reasoning(payload)
                record_id = uuid.uuid4().hex[:12]
                model = payload.get("model", {})
                model_label = " / ".join(str(model.get(k)) for k in ("provider", "name", "version") if model.get(k)) if isinstance(model, dict) else ""
                db.execute("INSERT INTO traces(id,trace_id,task_id,model_label,trace_json,analysis_json) VALUES(?,?,?,?,?,?)",
                    (record_id, payload.get("trace_id"), payload.get("task_id"), model_label,
                     json.dumps(payload), json.dumps(analysis)))
                db.commit()
                return self.send_json(201, {"id": record_id, "analysis": analysis})
            if path == "/api/compare":
                left = db.execute("SELECT trace_json FROM traces WHERE id=?", (payload.get("left"),)).fetchone()
                right = db.execute("SELECT trace_json FROM traces WHERE id=?", (payload.get("right"),)).fetchone()
                if left is None or right is None:
                    return self.send_json(404, {"error": "both saved trace IDs must exist"})
                return self.send_json(200, compare_reasoning(json.loads(left[0]), json.loads(right[0])))
            return self.send_json(404, {"error": "not found"})
        except (ValueError, json.JSONDecodeError) as exc:
            return self.send_json(400, {"error": str(exc)})
        finally:
            db.close()

    def log_message(self, *_args):
        pass


def main():
    parser = argparse.ArgumentParser(description="The Atlas local reasoning analysis application")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8766)
    parser.add_argument("--db", default="atlas_reasoning.sqlite")
    args = parser.parse_args()
    Handler.db_path = args.db
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"The Atlas Reasoning Lab: http://{args.host}:{args.port} (SQLite: {args.db})")
    server.serve_forever()


if __name__ == "__main__":
    main()
