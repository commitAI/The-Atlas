"""Local model-agnostic experiment workbench."""
import argparse, json, sqlite3, uuid
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

VERDICTS = {"supported", "contradicted", "unknown"}
CONDITIONS = ("baseline", "atlas", "length_matched_control", "alternative_framework")
def now(): return datetime.now(timezone.utc).isoformat()
def connect(path):
 db=sqlite3.connect(path); db.row_factory=sqlite3.Row; db.execute("PRAGMA foreign_keys=ON")
 db.executescript('''CREATE TABLE IF NOT EXISTS experiments(id TEXT PRIMARY KEY,name TEXT NOT NULL,created_at TEXT NOT NULL,config_json TEXT NOT NULL); CREATE TABLE IF NOT EXISTS trials(id TEXT PRIMARY KEY,experiment_id TEXT NOT NULL REFERENCES experiments(id),agent TEXT NOT NULL,task_id TEXT NOT NULL,category TEXT,condition_name TEXT NOT NULL,frame_id TEXT NOT NULL,evidence TEXT NOT NULL,claim TEXT NOT NULL,frame_text TEXT NOT NULL,intervention TEXT NOT NULL,gold_verdict TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'pending',verdict TEXT,explanation TEXT,submitted_at TEXT,model_label TEXT,latency_ms INTEGER); CREATE INDEX IF NOT EXISTS idx_trials_work ON trials(experiment_id,agent,status);'''); db.commit(); return db
def create_experiment(db,payload):
 name=payload.get('name'); agents=payload.get('agents'); tasks=payload.get('tasks'); interventions=payload.get('interventions',{}); conditions=payload.get('conditions',list(CONDITIONS))
 if not isinstance(name,str) or not name.strip(): raise ValueError('name is required')
 if not isinstance(agents,list) or not agents or any(not isinstance(a,str) or not a.strip() for a in agents): raise ValueError('agents must be a non-empty list of labels')
 if len(set(agents))!=len(agents): raise ValueError('agent labels must be unique')
 if not isinstance(tasks,list) or not tasks: raise ValueError('tasks must be a non-empty list')
 if not isinstance(conditions,list) or not conditions or any(c not in CONDITIONS for c in conditions): raise ValueError('invalid conditions')
 for t in tasks:
  if not all(k in t for k in ('task_id','evidence','claim','gold_verdict','frames')) or t['gold_verdict'] not in VERDICTS or not isinstance(t['frames'],list) or not t['frames']: raise ValueError('invalid task definition')
 eid=uuid.uuid4().hex[:12]; config={'agents':agents,'conditions':conditions,'task_count':len(tasks),'interventions':interventions}; db.execute('INSERT INTO experiments VALUES(?,?,?,?)',(eid,name.strip(),now(),json.dumps(config))); count=0
 for agent in agents:
  for task in tasks:
   for frame in task['frames']:
    if not frame.get('frame_id') or not isinstance(frame.get('text'),str): raise ValueError('frames need frame_id and text')
    for condition in conditions:
     db.execute('INSERT INTO trials(id,experiment_id,agent,task_id,category,condition_name,frame_id,evidence,claim,frame_text,intervention,gold_verdict) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',(uuid.uuid4().hex[:16],eid,agent,task['task_id'],task.get('category'),condition,frame['frame_id'],task['evidence'],task['claim'],frame['text'],interventions.get(condition,''),task['gold_verdict'])); count+=1
 db.commit(); return {'experiment_id':eid,'trial_count':count,'agents':agents,'conditions':conditions}
def get_work(db,eid,agent,limit=1):
 rows=db.execute("SELECT * FROM trials WHERE experiment_id=? AND agent=? AND status='pending' ORDER BY task_id,frame_id,condition_name LIMIT ?",(eid,agent,limit)).fetchall()
 keys=('id','agent','task_id','category','condition_name','frame_id','evidence','claim','frame_text','intervention')
 return [{k:r[k] for k in keys} for r in rows]
def submit_result(db,eid,tid,payload):
 verdict=payload.get('verdict'); explanation=payload.get('explanation','')
 if verdict not in VERDICTS: raise ValueError('verdict must be supported, contradicted, or unknown')
 if not isinstance(explanation,str): raise ValueError('explanation must be a string')
 cur=db.execute("UPDATE trials SET status='submitted',verdict=?,explanation=?,submitted_at=?,model_label=?,latency_ms=? WHERE id=? AND experiment_id=? AND status='pending'",(verdict,explanation,now(),payload.get('model_label'),payload.get('latency_ms'),tid,eid)); db.commit()
 if cur.rowcount!=1: raise ValueError('trial not found, already submitted, or belongs to another experiment')
 return {'accepted':True,'trial_id':tid}
def report(db,eid):
 exp=db.execute('SELECT * FROM experiments WHERE id=?',(eid,)).fetchone()
 if not exp: raise KeyError('experiment not found')
 rows=db.execute('SELECT * FROM trials WHERE experiment_id=?',(eid,)).fetchall()
 def stats(group):
  done=[r for r in group if r['status']=='submitted']; n=len(group); correct=sum(r['verdict']==r['gold_verdict'] for r in done)
  return {'trials':n,'submitted':len(done),'pending':n-len(done),'accuracy':correct/len(done) if done else None,'correct':correct,'unknown_rate':sum(r['verdict']=='unknown' for r in done)/len(done) if done else None}
 agents=sorted({r['agent'] for r in rows}); conditions=sorted({r['condition_name'] for r in rows}); confusion={g:{p:0 for p in sorted(VERDICTS)} for g in sorted(VERDICTS)}
 for r in rows:
  if r['status']=='submitted': confusion[r['gold_verdict']][r['verdict']]+=1
 return {'experiment_id':eid,'name':exp['name'],'created_at':exp['created_at'],'overall':stats(rows),'by_agent':{a:stats([r for r in rows if r['agent']==a]) for a in agents},'by_condition':{c:stats([r for r in rows if r['condition_name']==c]) for c in conditions},'confusion':confusion,'interpretation':'Descriptive results only; no causal or generalization claim.'}
DASHBOARD = r"""
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>The Atlas — Experiment Workbench</title>
<style>
:root{color-scheme:dark;font:15px system-ui;background:#10151c;color:#e8edf3}body{max-width:1100px;margin:36px auto;padding:0 20px}h1{font-size:30px;margin-bottom:4px}.muted{color:#9eabb9}.grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}section{background:#19222d;border:1px solid #344252;border-radius:12px;padding:18px;margin:18px 0}textarea,input,select{box-sizing:border-box;width:100%;background:#0e151d;color:#e8edf3;border:1px solid #46586b;border-radius:7px;padding:10px;margin:6px 0 12px}textarea{min-height:240px;font:13px ui-monospace,monospace}button{background:#d9e7f7;color:#14202b;border:0;border-radius:7px;padding:10px 15px;font-weight:650;cursor:pointer;margin:4px 4px 4px 0}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#0e151d;padding:12px;border-radius:8px;max-height:420px;overflow:auto}.status{color:#9ee6bd;min-height:1.5em}@media(max-width:700px){.grid{grid-template-columns:1fr}}
</style></head><body>
<h1>The Atlas <span class="muted">/ Experiment Workbench</span></h1><p class="muted">Create a controlled task schedule, let separate AI agents work through it, and inspect their submitted results. This is a research tool, not a claim of model improvement.</p>
<section><h2>1 · Create experiment</h2><label>Experiment definition (JSON)</label><textarea id="definition">{
  "name": "First cross-agent pilot",
  "agents": ["copilot", "gemini"],
  "conditions": ["baseline", "atlas"],
  "interventions": {
    "baseline": "",
    "atlas": "Evaluate evidence, identify missing premises, and state what would falsify the claim."
  },
  "tasks": [
    {
      "task_id": "logic-01",
      "category": "deduction",
      "evidence": "Every square is a rectangle. Shape A is a square.",
      "claim": "Shape A is a rectangle.",
      "gold_verdict": "supported",
      "frames": [{"frame_id": "neutral", "text": "Assess the claim using only the evidence."}]
    },
    {
      "task_id": "logic-02",
      "category": "insufficient-evidence",
      "evidence": "A review describes a laptop as light. No weight is provided.",
      "claim": "The laptop weighs less than one kilogram.",
      "gold_verdict": "unknown",
      "frames": [{"frame_id": "neutral", "text": "Assess the claim using only the evidence."}]
    }
  ]
}</textarea><button onclick="createExperiment()">Create experiment</button><div id="created" class="status"></div></section>
<div class="grid"><section><h2>2 · Agent work</h2><label>Experiment ID</label><input id="eid" placeholder="Created experiment ID"><label>Agent label</label><input id="agent" value="participant-a"><button onclick="nextWork()">Get next trial</button><div id="work"></div><label>Verdict</label><select id="verdict"><option>supported</option><option>contradicted</option><option>unknown</option></select><label>Explanation</label><textarea id="explanation" style="min-height:90px" placeholder="Paste the agent's reasoning here"></textarea><label>Model / version label</label><input id="model" placeholder="e.g. model name and version"><button onclick="submitWork()">Submit result</button><div id="submitted" class="status"></div></section>
<section><h2>3 · Results</h2><button onclick="loadReport()">Refresh report</button><pre id="report">No report loaded yet.</pre></section></div>
<script>
let current=null;
const $=id=>document.getElementById(id);
async function call(url,opts={}){const r=await fetch(url,{headers:{'Content-Type':'application/json'},...opts});const j=await r.json();if(!r.ok)throw Error(j.error||r.statusText);return j}
async function createExperiment(){try{const x=await call('/api/experiments',{method:'POST',body:$('definition').value});$('eid').value=x.experiment_id;$('created').textContent='Created '+x.experiment_id+' · '+x.trial_count+' trials';}catch(e){$('created').textContent=e.message}}
async function nextWork(){try{const x=await call('/api/experiments/'+$('eid').value+'/work?agent='+encodeURIComponent($('agent').value)+'&limit=1');current=x[0]||null;$('work').innerHTML=current?'<pre>'+JSON.stringify(current,null,2)+'</pre>':'<p class="muted">No pending trials for this agent.</p>';if(current)$('submitted').textContent='';}catch(e){$('work').textContent=e.message}}
async function submitWork(){if(!current){$('submitted').textContent='Get a trial first.';return}try{await call('/api/experiments/'+$('eid').value+'/trials/result',{method:'POST',body:JSON.stringify({trial_id:current.id,verdict:$('verdict').value,explanation:$('explanation').value,model_label:$('model').value})});$('submitted').textContent='Result saved. Get the next trial.';current=null;loadReport()}catch(e){$('submitted').textContent=e.message}}
async function loadReport(){try{$('report').textContent=JSON.stringify(await call('/api/experiments/'+$('eid').value+'/report'),null,2)}catch(e){$('report').textContent=e.message}}
</script></body></html>
"""

class Handler(BaseHTTPRequestHandler):
 db_path='atlas_workbench.sqlite'
 def send_json(self,status,obj):
  body=json.dumps(obj,indent=2).encode(); self.send_response(status); self.send_header('Content-Type','application/json'); self.send_header('Content-Length',str(len(body))); self.end_headers(); self.wfile.write(body)
 def body(self): return json.loads(self.rfile.read(int(self.headers.get('Content-Length','0'))) or b'{}')
 def do_GET(self):
  p=urlparse(self.path); parts=p.path.strip('/').split('/'); q=parse_qs(p.query); db=connect(self.db_path)
  try:
   if p.path=='/':
    body=DASHBOARD.encode(); self.send_response(200); self.send_header('Content-Type','text/html; charset=utf-8'); self.send_header('Content-Length',str(len(body))); self.end_headers(); self.wfile.write(body); return
   if p.path=='/api/health': return self.send_json(200,{'ok':True,'service':'atlas-workbench'})
   if parts==['api','experiments']: return self.send_json(200,[dict(r) for r in db.execute('SELECT id,name,created_at FROM experiments ORDER BY created_at DESC')])
   if len(parts)==4 and parts[:2]==['api','experiments'] and parts[3]=='work':
    agent=q.get('agent',[''])[0]
    if not agent: return self.send_json(400,{'error':'agent query parameter required'})
    return self.send_json(200,get_work(db,parts[2],agent,int(q.get('limit',['1'])[0])))
   if len(parts)==4 and parts[:2]==['api','experiments'] and parts[3]=='report': return self.send_json(200,report(db,parts[2]))
   return self.send_json(404,{'error':'not found'})
  except KeyError as e: return self.send_json(404,{'error':str(e)})
  except Exception as e: return self.send_json(400,{'error':str(e)})
  finally: db.close()
 def do_POST(self):
  parts=urlparse(self.path).path.strip('/').split('/'); db=connect(self.db_path)
  try:
   data=self.body()
   if parts==['api','experiments']: return self.send_json(201,create_experiment(db,data))
   if len(parts)==5 and parts[:2]==['api','experiments'] and parts[3:]==['trials','result']: return self.send_json(200,submit_result(db,parts[2],data.get('trial_id',''),data))
   return self.send_json(404,{'error':'not found'})
  except Exception as e: return self.send_json(400,{'error':str(e)})
  finally: db.close()
 def log_message(self,*args): pass
def main():
 p=argparse.ArgumentParser(description='Local Atlas multi-agent experiment workbench'); p.add_argument('--host',default='127.0.0.1'); p.add_argument('--port',type=int,default=8765); p.add_argument('--db',default='atlas_workbench.sqlite'); a=p.parse_args(); Handler.db_path=a.db; server=ThreadingHTTPServer((a.host,a.port),Handler); print(f'Atlas Workbench: http://{a.host}:{a.port} (SQLite: {a.db})'); server.serve_forever()
if __name__=='__main__': main()
