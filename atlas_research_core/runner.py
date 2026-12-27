import csv
import hashlib
import json
import os
import random
import sqlite3
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

from .adapters import resolve_inference_settings
from .scoring import build_report

CONDITIONS = ("baseline", "length_matched_control", "atlas", "alternative_framework")
VERDICTS = ("supported", "contradicted", "unknown")
SYSTEM = (
    'Return one JSON object with keys "verdict" and "explanation". '
    'verdict must be supported, contradicted, or unknown. '
    'Evaluate the factual CLAIM using only the EVIDENCE. '
    'Do not add facts that are not supplied.'
)

def digest(value):
    if not isinstance(value, str):
        value = json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(value.encode("utf-8")).hexdigest()

def _ensure_column(conn, table, name, declaration):
    columns = {row[1] for row in conn.execute(f"PRAGMA table_info({table})")}
    if name not in columns:
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {name} {declaration}")

def _usage_counts(usage):
    if not isinstance(usage, dict):
        return None, None
    input_tokens = usage.get("prompt_tokens", usage.get("input_tokens"))
    output_tokens = usage.get("completion_tokens", usage.get("output_tokens"))
    if isinstance(input_tokens, bool) or not isinstance(input_tokens, int):
        input_tokens = None
    if isinstance(output_tokens, bool) or not isinstance(output_tokens, int):
        output_tokens = None
    return input_tokens, output_tokens

def _adapter_metadata(adapter, inference_settings):
    metadata = {"name": adapter, "inference_settings": inference_settings}
    if adapter == "openai-compatible":
        base = os.environ.get("ATLAS_OPENAI_BASE_URL", "")
        if base:
            parsed = urlsplit(base)
            metadata["endpoint_host"] = parsed.hostname
            metadata["endpoint_path"] = parsed.path
        metadata["requested_model"] = os.environ.get("ATLAS_OPENAI_MODEL") or None
    elif adapter == "demo":
        metadata["synthetic"] = True
    return metadata

def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def load_bank(path):
    bank = load_json(path)
    tasks = bank.get("tasks")
    if not isinstance(tasks, list) or not tasks:
        raise ValueError("task bank must contain a non-empty tasks array")
    seen = set()
    for task in tasks:
        required = ("task_id", "evidence", "claim", "gold_verdict", "frames")
        if any(key not in task for key in required):
            raise ValueError(f"incomplete task: {task.get('task_id', '<unknown>')}")
        if task["task_id"] in seen:
            raise ValueError(f"duplicate task_id: {task['task_id']}")
        seen.add(task["task_id"])
        if task["gold_verdict"] not in VERDICTS:
            raise ValueError(f"invalid gold verdict: {task['task_id']}")
        if not isinstance(task["frames"], list) or len(task["frames"]) < 2:
            raise ValueError(f"each task needs at least two frames: {task['task_id']}")
        frame_ids = [f.get("frame_id") for f in task["frames"]]
        if len(set(frame_ids)) != len(frame_ids) or any(not f for f in frame_ids):
            raise ValueError(f"frame IDs must be unique and non-empty: {task['task_id']}")
    return bank

def build_prompt(task, frame, condition, atlas, control, alternative):
    parts = [SYSTEM]
    if condition == "atlas":
        parts += ["ATLAS CANDIDATE INTERVENTION (may be criticized or rejected):", atlas]
    elif condition == "length_matched_control":
        parts += ["GENERAL TASK-ORGANIZATION CONTROL:", control]
    elif condition == "alternative_framework":
        parts += ["INDEPENDENT EVIDENCE-REASONING FRAMEWORK:", alternative]
    parts += [
        "EVIDENCE: " + task["evidence"],
        "FRAME: " + frame["text"],
        "CLAIM: " + task["claim"],
    ]
    return "\n\n".join(parts)

def validate(response):
    if not isinstance(response, dict):
        raise ValueError("adapter response must be a JSON object")
    if response.get("verdict") not in VERDICTS:
        raise ValueError("verdict must be supported, contradicted, or unknown")
    if not isinstance(response.get("explanation"), str):
        raise ValueError("explanation must be a string")
    return response

def init_db(conn):
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS runs(
      run_id TEXT PRIMARY KEY, started_utc TEXT, adapter TEXT, model_label TEXT,
      seed INTEGER, replicates INTEGER, atlas_sha256 TEXT, atlas_version TEXT,
      control_sha256 TEXT, alternative_sha256 TEXT, task_bank_sha256 TEXT,
      prereg_sha256 TEXT, metadata_json TEXT
    );
    CREATE TABLE IF NOT EXISTS trials(
      trial_id TEXT PRIMARY KEY, run_id TEXT, task_id TEXT, category TEXT,
      condition TEXT, frame_id TEXT, replicate INTEGER, order_index INTEGER,
      blind_id TEXT, prompt_sha256 TEXT, prompt TEXT, response_json TEXT,
      verdict TEXT, gold_verdict TEXT, correct INTEGER, valid INTEGER,
      latency_ms INTEGER, usage_json TEXT, model_returned TEXT,
      provider_request_id TEXT, finish_reason TEXT, error TEXT
    );
    """
    # Forward-only migrations preserve existing records and add nullable fields.
    _ensure_column(conn, "runs", "alternative_sha256", "TEXT")
    for name, declaration in (
        ("category", "TEXT"),
        ("model_returned", "TEXT"),
        ("provider_request_id", "TEXT"),
        ("finish_reason", "TEXT"),
        ("input_tokens", "INTEGER"),
        ("output_tokens", "INTEGER"),
        ("evidence_text", "TEXT"),
        ("claim_text", "TEXT"),
        ("frame_text", "TEXT"),
    ):
        _ensure_column(conn, "trials", name, declaration)
    columns = {row[1] for row in conn.execute("PRAGMA table_info(trials)")}
    if "returned_model" in columns:
        conn.execute(
            "UPDATE trials SET model_returned=returned_model "
            "WHERE model_returned IS NULL AND returned_model IS NOT NULL"
        )
    conn.commit()
)

def execute(args, adapter_fn):
    atlas = Path(args.atlas_file).read_text(encoding="utf-8")
    control = Path(args.control_file).read_text(encoding="utf-8")
    alternative = Path(args.alternative_file).read_text(encoding="utf-8")
    bank = load_bank(args.task_bank)
    prereg = load_json(args.preregistration)
    if args.replicates < 1:
        raise ValueError("replicates must be >= 1")

    # Resolve settings once, before creating the run record. The exact same
    # object is recorded and passed to every adapter request.
    if args.adapter == "openai-compatible":
        inference_settings = resolve_inference_settings(
            getattr(args, "temperature", None)
        )
    else:
        inference_settings = {
            "temperature": None,
            "response_format": None,
            "timeout_seconds": None,
        }

    rng = random.Random(args.seed)
    schedule = []
    for replicate in range(args.replicates):
        for task in bank["tasks"]:
            for frame in task["frames"]:
                for condition in CONDITIONS:
                    schedule.append((replicate, task, frame, condition))
    rng.shuffle(schedule)
    schedule_record = [
        {"replicate": replicate, "task_id": task["task_id"],
         "condition": condition, "frame_id": frame["frame_id"], "order_index": index}
        for index, (replicate, task, frame, condition) in enumerate(schedule)
    ]
    schedule_sha256 = digest(schedule_record)

    run_id = uuid.uuid4().hex[:12]
    conn = sqlite3.connect(args.db)
    init_db(conn)
    metadata = {
        "task_count": len(bank["tasks"]),
        "trial_count": len(schedule),
        "conditions": list(CONDITIONS),
        "atlas_chars": len(atlas),
        "control_chars": len(control),
        "alternative_chars": len(alternative),
        "control_to_atlas_char_ratio": round(len(control) / len(atlas), 4),
        "alternative_to_atlas_char_ratio": round(len(alternative) / len(atlas), 4),
        "length_match_status": "approximate character matching; tokenizer-level matching not established",
        "inference_settings": inference_settings,
        "adapter_config": _adapter_metadata(args.adapter, inference_settings),
        "schedule_sha256": schedule_sha256,
        "blind_id_scheme": "run_scoped_sha256_64bit_v1",
        "python_runner": "atlas-research-core-1.1.3",
    }
    conn.execute(
        """INSERT INTO runs
        (run_id,started_utc,adapter,model_label,seed,replicates,atlas_sha256,
         atlas_version,control_sha256,alternative_sha256,task_bank_sha256,
         prereg_sha256,metadata_json) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (run_id, datetime.now(timezone.utc).isoformat(), args.adapter,
         args.model_label, args.seed, args.replicates, digest(atlas),
         args.atlas_version, digest(control), digest(alternative),
         digest(bank), digest(prereg), json.dumps(metadata, sort_keys=True))
    )
    errors = 0
    for index, (replicate, task, frame, condition) in enumerate(schedule):
        prompt = build_prompt(task, frame, condition, atlas, control, alternative)
        started = time.perf_counter()
        response, error = {}, None
        valid, verdict, correct = 0, None, None
        usage = model_returned = request_id = finish_reason = None
        input_tokens = output_tokens = None
        try:
            response = adapter_fn(prompt, inference_settings)
            validate(response)
            valid = 1
            verdict = response["verdict"]
            correct = int(verdict == task["gold_verdict"])
            usage = response.get("usage")
            input_tokens, output_tokens = _usage_counts(usage)
            model_returned = response.get("model")
            request_id = response.get("request_id") or response.get("provider_request_id")
            finish_reason = response.get("finish_reason")
        except Exception as exc:
            error = f"{type(exc).__name__}: {exc}"
            errors += 1
        latency = int((time.perf_counter() - started) * 1000)
        conn.execute(
            """INSERT INTO trials
            (trial_id,run_id,task_id,category,condition,frame_id,replicate,order_index,
             blind_id,prompt_sha256,prompt,response_json,verdict,gold_verdict,correct,
             valid,latency_ms,usage_json,model_returned,provider_request_id,finish_reason,
             error,input_tokens,output_tokens,evidence_text,claim_text,frame_text)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (uuid.uuid4().hex, run_id, task["task_id"], task.get("category", "unspecified"),
             condition, frame["frame_id"], replicate, index,
             "B" + digest(f"{run_id}:{index}")[:16], digest(prompt), prompt,
             json.dumps(response, ensure_ascii=False), verdict, task["gold_verdict"],
             correct, valid, latency,
             json.dumps(usage) if usage is not None else None,
             model_returned, request_id, finish_reason, error, input_tokens, output_tokens,
             task["evidence"], task["claim"], frame["text"])
        )
        conn.commit()
    conn.close()
    return run_id, len(schedule), errors

def summary(db, run_id):
    conn = sqlite3.connect(db)
    rows = conn.execute("""
      SELECT condition, COUNT(*), SUM(valid), SUM(correct),
             AVG(latency_ms), SUM(CASE WHEN error IS NOT NULL THEN 1 ELSE 0 END)
      FROM trials WHERE run_id=? GROUP BY condition ORDER BY condition
    """, (run_id,)).fetchall()
    conditions = []
    for condition, total, valid, correct, latency, errors in rows:
        conditions.append({
            "condition": condition, "trials": total, "valid": valid or 0,
            "invalid_or_error": (total - (valid or 0)),
            "correct": correct or 0,
            "accuracy": (correct / valid) if valid else None,
            "mean_latency_ms": round(latency, 1) if latency is not None else None,
            "errors": errors or 0,
        })
    pairs = conn.execute("""
      SELECT condition, task_id, replicate,
             COUNT(DISTINCT verdict), COUNT(DISTINCT frame_id), COUNT(*)
      FROM trials WHERE run_id=? AND valid=1
      GROUP BY condition, task_id, replicate
      HAVING COUNT(DISTINCT frame_id) >= 2
    """, (run_id,)).fetchall()
    flips = {}
    for condition, task_id, replicate, verdict_count, frame_count, n in pairs:
        item = flips.setdefault(condition, {"paired_task_replicates": 0, "verdict_flips": 0})
        item["paired_task_replicates"] += 1
        if verdict_count > 1:
            item["verdict_flips"] += 1
    over = conn.execute("""
      SELECT condition, SUM(CASE WHEN verdict IN ('supported','contradicted') THEN 1 ELSE 0 END), COUNT(*)
      FROM trials WHERE run_id=? AND valid=1 AND gold_verdict='unknown'
      GROUP BY condition
    """, (run_id,)).fetchall()
    overclaim = {c: {"unknown_cases_overclaimed": n or 0, "valid_unknown_cases": total or 0,
                     "rate": (n / total) if total else None} for c, n, total in over}
    scored_rows = conn.execute("""
      SELECT condition, task_id, frame_id, verdict, valid, gold_verdict
      FROM trials WHERE run_id=? ORDER BY order_index
    """, (run_id,)).fetchall()
    categorical_records = [
        {"condition": condition, "task_id": task_id, "frame_id": frame_id,
         "verdict": verdict, "valid": valid, "gold_verdict": gold_verdict}
        for condition, task_id, frame_id, verdict, valid, gold_verdict in scored_rows
    ]
    run = conn.execute("SELECT metadata_json FROM runs WHERE run_id=?", (run_id,)).fetchone()
    conn.close()
    return {
        "conditions": conditions,
        "frame_sensitivity": flips,
        "unknown_case_overclaim": overclaim,
        "categorical_scoring": build_report(categorical_records),
        "run_metadata": json.loads(run[0]) if run else {},
        "interpretation": "Descriptive pilot metrics only. No inferential statistics, confidence intervals, or general capability claims."
    }

def export_blind(db, run_id, path):
    conn = sqlite3.connect(db)
    rows = conn.execute("""
      SELECT blind_id, evidence_text, frame_text, claim_text, verdict, response_json
      FROM trials WHERE run_id=? AND valid=1 ORDER BY blind_id
    """, (run_id,)).fetchall()
    conn.close()
    with open(path, "w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["blind_id", "evidence", "frame_text", "claim",
                         "model_verdict", "explanation_for_blinded_review"])
        for blind_id, evidence, frame_text, claim, verdict, raw in rows:
            writer.writerow([blind_id, evidence, frame_text, claim, verdict,
                             json.loads(raw).get("explanation", "")])

def export_condition_key(db, run_id, path):
    """Export the condition mapping separately; restrict access until scoring is locked."""
    conn = sqlite3.connect(db)
    rows = conn.execute("""
      SELECT blind_id, condition FROM trials WHERE run_id=? ORDER BY order_index
    """, (run_id,)).fetchall()
    conn.close()
    with open(path, "w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["blind_id", "condition"])
        writer.writerows(rows)
