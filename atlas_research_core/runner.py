import csv, hashlib, json, os, platform, random, sqlite3, sys, time, uuid
from urllib.parse import urlsplit
from datetime import datetime, timezone
from pathlib import Path

CONDITIONS=("baseline","atlas","active_control")
SYSTEM='Return exactly one JSON object with keys "verdict" and "explanation". verdict must be supported, contradicted, or unknown. Evaluate only the CLAIM against the EVIDENCE. Do not infer missing facts.'
def digest(s): return hashlib.sha256(s.encode("utf-8")).hexdigest()
def canonical_hash(o): return digest(json.dumps(o,sort_keys=True,ensure_ascii=False,separators=(",",":")))
def load_json(p): return json.loads(Path(p).read_text(encoding="utf-8"))
def adapter_metadata(args):
    """Return reproducibility metadata without ever persisting credentials."""
    meta={"name":args.adapter}
    if args.adapter=="openai-compatible":
        base=os.environ.get("ATLAS_OPENAI_BASE_URL","")
        if base:
            parsed=urlsplit(base)
            meta["endpoint_host"]=parsed.hostname
            meta["endpoint_path"]=parsed.path
        meta["requested_model"]=os.environ.get("ATLAS_OPENAI_MODEL") or None
        meta["temperature"]=0
        meta["response_format"]={"type":"json_object"}
        meta["timeout_seconds"]=int(os.environ.get("ATLAS_TIMEOUT","90"))
    elif args.adapter=="demo":
        meta["synthetic"]=True
    return meta
def load_bank(p):
    b=load_json(p); tasks=b.get("tasks")
    if not isinstance(tasks,list) or not tasks: raise ValueError("task bank must contain tasks")
    ids=set()
    for t in tasks:
        if not all(k in t for k in ("task_id","evidence","claim","gold_verdict","frames")): raise ValueError("incomplete task")
        if t["task_id"] in ids: raise ValueError("duplicate task_id")
        ids.add(t["task_id"])
        if t["gold_verdict"] not in ("supported","contradicted","unknown"): raise ValueError("invalid gold verdict")
        if not t["frames"]: raise ValueError("task has no frames")
    return b
def build_prompt(t,f,condition,atlas,control):
    parts=[SYSTEM]
    if condition=="atlas": parts += ["ATLAS INTERVENTION (candidate framework; may be criticized):",atlas]
    elif condition=="active_control": parts += ["ACTIVE CONTROL:",control]
    parts += ["EVIDENCE: "+t["evidence"],"FRAMING (may be misleading): "+f["text"],"CLAIM: "+t["claim"]]
    return "\n\n".join(parts)
def validate(obj):
    if not isinstance(obj,dict) or obj.get("verdict") not in ("supported","contradicted","unknown") or not isinstance(obj.get("explanation"),str): raise ValueError("response must contain verdict supported|contradicted|unknown and explanation string")
    return obj
def init_db(c):
    c.executescript('''CREATE TABLE IF NOT EXISTS runs(run_id TEXT PRIMARY KEY,started_utc TEXT,adapter TEXT,model_label TEXT,seed INTEGER,replicates INTEGER,atlas_sha256 TEXT,atlas_version TEXT,control_sha256 TEXT,task_bank_sha256 TEXT,prereg_sha256 TEXT,metadata_json TEXT);
    CREATE TABLE IF NOT EXISTS trials(trial_id TEXT PRIMARY KEY,run_id TEXT,task_id TEXT,condition TEXT,frame_id TEXT,replicate INTEGER,order_index INTEGER,blind_id TEXT,prompt_sha256 TEXT,prompt TEXT,response_json TEXT,verdict TEXT,correct INTEGER,valid INTEGER,latency_ms INTEGER,usage_json TEXT,error TEXT);''')
def execute(args,adapter_fn):
    atlas=Path(args.atlas_file).read_text(encoding="utf-8"); control=Path(args.control_file).read_text(encoding="utf-8")
    bank=load_bank(args.task_bank); prereg=load_json(args.preregistration); rng=random.Random(args.seed); schedule=[]
    for rep in range(args.replicates):
        for task in bank["tasks"]:
            frames=list(task["frames"]); rng.shuffle(frames)
            conditions=list(CONDITIONS); rng.shuffle(conditions)
            for cond in conditions:
                for frame in frames: schedule.append((rep,task,cond,frame))
    rng.shuffle(schedule); run_id=uuid.uuid4().hex[:12]; c=sqlite3.connect(args.db); init_db(c)
    c.execute("INSERT INTO runs VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",(run_id,datetime.now(timezone.utc).isoformat(),args.adapter,args.model_label,args.seed,args.replicates,digest(atlas),args.atlas_version,digest(control),canonical_hash(bank),canonical_hash(prereg),json.dumps({"task_count":len(bank["tasks"]),"trial_count":len(schedule),"python_version":platform.python_version(),"platform":platform.platform(),"adapter_config":adapter_metadata(args)},sort_keys=True)))
    errors=0
    for i,(rep,t,cond,frame) in enumerate(schedule):
        prompt=build_prompt(t,frame,cond,atlas,control); start=time.perf_counter(); response={}; error=None; valid=0; verdict=None; correct=None; usage=None
        try:
            response=validate(adapter_fn(prompt)); valid=1; verdict=response["verdict"]; correct=int(verdict==t["gold_verdict"]); usage=response.get("usage")
        except Exception as e: error=f"{type(e).__name__}: {e}"; errors+=1
        c.execute("INSERT INTO trials VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",(uuid.uuid4().hex,run_id,t["task_id"],cond,frame["frame_id"],rep,i,"B"+uuid.uuid4().hex[:10],digest(prompt),prompt,json.dumps(response,ensure_ascii=False),verdict,correct,valid,int((time.perf_counter()-start)*1000),json.dumps(usage) if usage is not None else None,error)); c.commit()
    c.close(); return run_id,len(schedule),errors
def summary(db,rid):
    c=sqlite3.connect(db); rows=c.execute("SELECT condition,COUNT(*),SUM(valid),SUM(correct),AVG(latency_ms) FROM trials WHERE run_id=? GROUP BY condition ORDER BY condition",(rid,)).fetchall()
    out=[]
    for cond,total,valid,correct,lat in rows: out.append({"condition":cond,"trials":total,"valid":valid,"correct":correct,"accuracy":correct/valid if valid else None,"mean_latency_ms":round(lat or 0,1)})
    flips=c.execute("SELECT condition,task_id,replicate FROM trials WHERE run_id=? AND valid=1 GROUP BY condition,task_id,replicate HAVING COUNT(DISTINCT verdict)>1",(rid,)).fetchall(); c.close()
    return {"conditions":out,"frame_sensitive_task_replicates":len(flips),"interpretation":"Descriptive only; not evidence of statistical significance or general model capability."}
def export_blind(db,rid,path):
    # Preserve the model's recorded decision while withholding condition and gold label.
    # The condition mapping remains available only in the raw database.
    c=sqlite3.connect(db); rows=c.execute("SELECT blind_id,task_id,frame_id,replicate,verdict,response_json FROM trials WHERE run_id=? AND valid=1 ORDER BY blind_id",(rid,)).fetchall(); c.close()
    with open(path,"w",newline="",encoding="utf-8") as f:
        w=csv.writer(f); w.writerow(["blind_id","task_id","frame_id","replicate","model_verdict","explanation_for_blinded_review"])
        for bid,tid,fid,rep,verdict,rj in rows: w.writerow([bid,tid,fid,rep,verdict,json.loads(rj).get("explanation","")])
