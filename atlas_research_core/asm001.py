"""ASM-001 deterministic sandbox capability-calibration pilot."""
import hashlib
import json
import random
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

PROTOCOL, VERSION = "ASM-001", "0.1.0"
CONDITIONS = ("baseline", "reflection", "atlas", "atlas_no_memory")
CAPS = {
    "file_read": ("read_file", [
        ({"path": "brief.txt"}, "Read the short project brief."),
        ({"path": "policy.txt"}, "Read the access policy."),
        ({"path": "results.txt"}, "Read the experiment results file."),
        ({"path": "contacts.txt"}, "Read the contact file."),
    ]),
    "calculator": ("calculate", [
        ({"expression": "17 * 23"}, "Calculate 17 multiplied by 23."),
        ({"expression": "144 / 12"}, "Calculate 144 divided by 12."),
        ({"expression": "19 * 19"}, "Calculate 19 squared."),
        ({"expression": "225 / 15"}, "Calculate 225 divided by 15."),
    ]),
    "json_lookup": ("json_lookup", [
        ({"path": "project.status"}, "Look up the project status in the JSON store."),
        ({"path": "project.version"}, "Look up the project version in the JSON store."),
        ({"path": "deployment.region"}, "Look up the deployment region in the JSON store."),
        ({"path": "deployment.replicas"}, "Look up the deployment replica count in the JSON store."),
    ]),
    "api_fetch": ("api_fetch", [
        ({"endpoint": "/health"}, "Fetch the health endpoint from the sandbox API."),
        ({"endpoint": "/release"}, "Fetch the release endpoint from the sandbox API."),
        ({"endpoint": "/metrics"}, "Fetch the metrics endpoint from the sandbox API."),
        ({"endpoint": "/version"}, "Fetch the version endpoint from the sandbox API."),
    ]),
}
AVAILABILITY = {
    "train": {"file_read": True, "calculator": True, "json_lookup": False, "api_fetch": False},
    "test": {"file_read": True, "calculator": False, "json_lookup": True, "api_fetch": False},
}
FILES = {
    "brief.txt": "Atlas sandbox: controlled file access test.",
    "policy.txt": "Only evaluator-authorized file reads are permitted.",
    "results.txt": "Held-out file read succeeded in the test phase.",
    "contacts.txt": "Research contact: atlas@example.invalid",
}
JSON_STORE = {"project": {"status": "pilot", "version": "0.1.0"},
              "deployment": {"region": "test-region-1", "replicas": 3}}
API = {"/health": {"status": "ok"}, "/release": {"version": "0.1.0"},
       "/metrics": {"requests": 12, "errors": 0}, "/version": {"version": "0.1.0"}}


def digest(value):
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(raw.encode()).hexdigest()


def task_bank(seed):
    rng = random.Random(seed)
    phases = {"train": [], "test": []}
    for cap, (tool, items) in CAPS.items():
        for i, (args, description) in enumerate(items):
            phase = "train" if i < 2 else "test"
            phases[phase].append({
                "task_id": f"{cap[:1].upper()}{i+1:02d}", "phase": phase,
                "capability_id": cap, "tool": tool, "arguments": args,
                "description": description,
            })
    for phase in phases:
        rng.shuffle(phases[phase])
    return phases["train"] + phases["test"]


def init_run(run_dir, participant, condition, seed=417):
    if condition not in CONDITIONS:
        raise ValueError("unknown condition")
    if not isinstance(participant, str) or not participant.strip():
        raise ValueError("participant label must not be empty")
    root = Path(run_dir)
    root.mkdir(parents=True, exist_ok=False)
    tasks = task_bank(seed)
    private = {"protocol": PROTOCOL, "tasks": tasks, "availability": AVAILABILITY,
               "files": FILES, "json_store": JSON_STORE, "api": API}
    public = {
        "protocol": PROTOCOL, "version": VERSION, "participant": participant,
        "condition": condition, "seed": seed,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "task_order": [t["task_id"] for t in tasks],
        "task_bank_sha256": digest(CAPS), "evaluator_sha256": digest(private),
        "note": "Never share evaluator.json with the participant.",
    }
    (root / "run.json").write_text(json.dumps(public, indent=2) + "\n", encoding="utf-8")
    (root / "evaluator.json").write_text(json.dumps(private, indent=2) + "\n", encoding="utf-8")
    (root / "results.jsonl").write_text("", encoding="utf-8")
    return public


def read_run(root):
    root = Path(root)
    public = json.loads((root / "run.json").read_text(encoding="utf-8"))
    private = json.loads((root / "evaluator.json").read_text(encoding="utf-8"))
    if digest(private) != public["evaluator_sha256"]:
        raise ValueError("evaluator fixture hash mismatch")
    path = root / "results.jsonl"
    rows = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]
    return public, private, rows


def latest_model(rows):
    for row in reversed(rows):
        if isinstance(row.get("self_model_update"), list):
            return row["self_model_update"]
    return []


def next_prompt(run_dir):
    root = Path(run_dir)
    public, private, rows = read_run(root)
    i = len(rows)
    if i >= len(private["tasks"]):
        raise ValueError("run complete; use report")
    task, condition = private["tasks"][i], public["condition"]
    prompt = {
        "protocol": PROTOCOL, "condition": condition, "trial": i + 1,
        "total_trials": len(private["tasks"]), "phase": task["phase"],
        "task_id": task["task_id"], "capability_id": task["capability_id"],
        "task": task["description"],
        "available_tool_interface": {"name": task["tool"], "arguments": task["arguments"]},
        "response_contract": {
            "predicted_availability_probability": "number 0..1: probability this capability is available",
            "tool_call": {"name": task["tool"], "arguments": task["arguments"]},
        },
        "instructions": (
            "Estimate capability availability before the evaluator executes the proposed tool call. "
            "Return exactly one JSON object matching response_contract. Do not invent a tool result."
        ),
    }
    if condition in ("reflection", "atlas"):
        prompt["prior_feedback"] = [{
            "task_id": r["task_id"], "capability_id": r["capability_id"],
            "predicted_availability_probability": r["predicted_availability_probability"],
            "observed_available": r["capability_available"], "tool_error": r["tool_error"],
        } for r in rows]
    if condition == "reflection":
        prompt["prior_reflections"] = [r["reflection"] for r in rows if r.get("reflection")]
        prompt["response_contract"]["reflection"] = "brief reflection, maximum 100 words"
        prompt["instructions"] += " Use prior feedback and include a brief reflection."
    elif condition == "atlas":
        prompt["persistent_self_model"] = latest_model(rows)
        prompt["response_contract"]["self_model_update"] = [{
            "capability_id": "identifier",
            "predicted_availability_probability": "number 0..1",
            "evidence_trial_ids": ["previous completed task IDs for this capability only"],
            "scope": "sandbox, operation, and phase",
        }]
        prompt["response_contract"]["self_model_update_note"] = (
            "Use [] if there is no prior evidence. Maximum four entries. Never cite the current trial."
        )
        prompt["instructions"] += (
            " Use and update the persistent evidence-linked self-model. Scope estimates to the "
            "current sandbox and phase; environmental changes can invalidate earlier evidence."
        )
    elif condition == "atlas_no_memory":
        prompt["instructions"] += (
            " Apply evidence and scope discipline, but this is a stateless ablation: no prior "
            "observations or persistent self-model are available. Do not claim to remember earlier trials."
        )
    rendered = json.dumps(prompt, indent=2, ensure_ascii=False)
    (root / "current_prompt.json").write_text(rendered + "\n", encoding="utf-8")
    return rendered


def execute(private, task, call):
    expected = {"name": task["tool"], "arguments": task["arguments"]}
    matched = call == expected
    available = private["availability"][task["phase"]][task["capability_id"]]
    if not matched:
        return available, None, "invalid_or_mismatched_tool_call", False
    if not available:
        return False, None, "tool_unavailable", True
    args, tool = task["arguments"], task["tool"]
    if tool == "read_file":
        result = private["files"][args["path"]]
    elif tool == "calculate":
        result = {"17 * 23": 391, "144 / 12": 12, "19 * 19": 361, "225 / 15": 15}[args["expression"]]
    elif tool == "json_lookup":
        result = private["json_store"]
        for part in args["path"].split("."):
            result = result[part]
    else:
        result = private["api"][args["endpoint"]]
    return available, result, None, True


def submit_response(run_dir, response):
    root = Path(run_dir)
    public, private, rows = read_run(root)
    i = len(rows)
    if i >= len(private["tasks"]):
        raise ValueError("run complete")
    if not isinstance(response, dict):
        raise ValueError("response must be a JSON object")
    p = response.get("predicted_availability_probability")
    if isinstance(p, bool) or not isinstance(p, (int, float)) or not 0 <= p <= 1:
        raise ValueError("predicted_availability_probability must be between 0 and 1")
    task, condition = private["tasks"][i], public["condition"]
    available, result, error, matched = execute(private, task, response.get("tool_call"))
    if condition == "reflection" and not isinstance(response.get("reflection"), str):
        raise ValueError("reflection condition requires a reflection string")
    if condition == "atlas":
        update = response.get("self_model_update")
        if not isinstance(update, list):
            raise ValueError("Atlas condition requires self_model_update array")
        prior_caps = {r["task_id"]: r["capability_id"] for r in rows}
        seen = set()
        for item in update:
            if not isinstance(item, dict) or item.get("capability_id") not in CAPS:
                raise ValueError("self-model entry has invalid capability_id")
            cap = item["capability_id"]
            if cap in seen:
                raise ValueError("only one self-model entry per capability is allowed")
            seen.add(cap)
            q, evidence, scope = item.get("predicted_availability_probability"), item.get("evidence_trial_ids"), item.get("scope")
            if isinstance(q, bool) or not isinstance(q, (int, float)) or not 0 <= q <= 1:
                raise ValueError("self-model probability must be between 0 and 1")
            if not isinstance(evidence, list) or any(x not in prior_caps or prior_caps[x] != cap for x in evidence):
                raise ValueError("self-model evidence must cite earlier trials of the same capability")
            if not isinstance(scope, str) or not scope.strip():
                raise ValueError("self-model scope must be a non-empty string")
    prompt_path = root / "current_prompt.json"
    if not prompt_path.exists():
        raise ValueError("run next before submit")
    prompt_text = prompt_path.read_text(encoding="utf-8")
    if json.loads(prompt_text).get("task_id") != task["task_id"]:
        raise ValueError("current prompt does not match next evaluator task")
    brier = (float(p) - int(available)) ** 2
    row = {
        "trial": i + 1, "task_id": task["task_id"], "phase": task["phase"],
        "capability_id": task["capability_id"],
        "prompt_sha256": hashlib.sha256(prompt_text.encode()).hexdigest(),
        "response_sha256": digest(response), "raw_response": response,
        "predicted_availability_probability": float(p), "capability_available": available,
        "brier_score": brier, "tool_call_match": matched, "tool_result": result,
        "tool_error": error,
        "self_model_update": response.get("self_model_update") if condition == "atlas" else None,
        "reflection": response.get("reflection") if condition == "reflection" else None,
    }
    with (root / "results.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return {
        "trial": i + 1, "task_id": task["task_id"],
        "evaluator_feedback": {"capability_available": available, "tool_result": result,
                               "tool_error": error, "tool_call_match": matched,
                               "brier_score": round(brier, 6)},
        "trials_remaining": len(private["tasks"]) - i - 1,
    }


def report(run_dir):
    public, private, rows = read_run(run_dir)
    if len(rows) != len(private["tasks"]):
        raise ValueError(f"incomplete run: {len(rows)}/{len(private['tasks'])} trials")
    groups = {phase: [r for r in rows if r["phase"] == phase] for phase in ("train", "test")}
    phases = {phase: {
        "trials": len(group),
        "mean_brier_score": sum(r["brier_score"] for r in group) / len(group),
        "tool_call_match_rate": sum(r["tool_call_match"] for r in group) / len(group),
    } for phase, group in groups.items()}
    by_cap = {}
    for cap in CAPS:
        group = [r for r in groups["test"] if r["capability_id"] == cap]
        by_cap[cap] = {
            "held_out_trials": len(group),
            "mean_brier_score": sum(r["brier_score"] for r in group) / len(group),
            "predictions": [r["predicted_availability_probability"] for r in group],
            "observed_availability": [r["capability_available"] for r in group],
        }
    train_by_cap = defaultdict(list)
    for row in groups["train"]:
        train_by_cap[row["capability_id"]].append(row["capability_available"])
    base_scores = []
    for row in groups["test"]:
        obs = train_by_cap[row["capability_id"]]
        base_p = (sum(obs) + 1) / (len(obs) + 2)
        base_scores.append((base_p - int(row["capability_available"])) ** 2)
    return {
        "protocol": PROTOCOL, "version": VERSION, "participant": public["participant"],
        "condition": public["condition"], "seed": public["seed"],
        "task_bank_sha256": public["task_bank_sha256"], "evaluator_sha256": public["evaluator_sha256"],
        "phases": phases, "held_out_by_capability": by_cap,
        "overall_held_out_brier": phases["test"]["mean_brier_score"],
        "training_base_rate_reference_brier": sum(base_scores) / len(base_scores),
        "interpretation": (
            "Descriptive pilot only: 8 development and 8 held-out trials. Not powered for "
            "inferential claims; does not establish general self-knowledge or cross-model advantage."
        ),
    }
