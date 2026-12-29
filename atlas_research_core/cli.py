import argparse
import json
from .runner import execute, summary, export_blind, export_condition_key
from .adapters import demo, openai_compatible
from .ledger import verify_ledger
from .records import export_run_records
from .evidence import validate_file


def main():
    parser = argparse.ArgumentParser(prog="atlas-research")
    commands = parser.add_subparsers(dest="action", required=True)
    run = commands.add_parser("run", help="run the historical Research Core 1.1.2 pilot")
    run.add_argument("--adapter", choices=["demo", "openai-compatible"], default="demo")
    run.add_argument("--db", default="atlas_rc11.sqlite")
    run.add_argument("--seed", type=int, default=417)
    run.add_argument("--replicates", type=int, default=1)
    run.add_argument("--atlas-file", default="archive/research/THE_ATLAS_v0.8.md")
    run.add_argument("--atlas-version", default="0.8-draft")
    run.add_argument("--control-file", default="length_matched_control.txt")
    run.add_argument("--alternative-file", default="alternative_framework.txt")
    run.add_argument("--task-bank", default="task_bank.json")
    run.add_argument("--preregistration", default="preregistration.json")
    run.add_argument("--model-label", default="unspecified")
    run.add_argument(
        "--temperature", type=float, default=None,
        help="Sampling temperature (0-2). Defaults to ATLAS_TEMPERATURE, then 0.",
    )
    report = commands.add_parser("report")
    report.add_argument("--db", default="atlas_rc11.sqlite")
    report.add_argument("--run-id", required=True)
    blind = commands.add_parser("export-blind")
    blind.add_argument("--db", default="atlas_rc11.sqlite")
    blind.add_argument("--run-id", required=True)
    blind.add_argument("--output", default="blind_review.csv")
    key = commands.add_parser("export-condition-key")
    key.add_argument("--db", default="atlas_rc11.sqlite")
    key.add_argument("--run-id", required=True)
    key.add_argument("--output", default="condition_key.csv")
    ledger = commands.add_parser("verify-ledger", help="verify an Atlas JSONL research ledger")
    ledger.add_argument("--path", default="atlas_research.jsonl")
    evidence = commands.add_parser("validate-evidence", help="validate the evidence status declared for one claim")
    evidence.add_argument("--path", required=True, help="path to an evidence assessment JSON file")
    export_records = commands.add_parser(
        "export-records", help="export a completed runner execution to linked Atlas research records"
    )
    export_records.add_argument("--db", default="atlas_rc11.sqlite")
    export_records.add_argument("--run-id", required=True)
    export_records.add_argument("--ledger", default="atlas_research.jsonl")
    reference = commands.add_parser(
        "reference-cycle", help="run a synthetic end-to-end research cycle without model calls"
    )
    reference.add_argument("--db", default="atlas-reference.sqlite")
    reference.add_argument("--artifacts", default="atlas-reference-artifacts")
    reference.add_argument("--run-id", default=None)
    inspect_run = commands.add_parser("inspect-run", help="run the four-condition schedule with Inspect AI")
    inspect_run.add_argument("--model", required=True)
    inspect_run.add_argument("--atlas-file", default="archive/research/THE_ATLAS_v0.8.md")
    inspect_run.add_argument("--control-file", default="length_matched_control.txt")
    inspect_run.add_argument("--alternative-file", default="alternative_framework.txt")
    inspect_run.add_argument("--task-bank", default="task_bank.json")
    inspect_run.add_argument("--seed", type=int, default=417)
    inspect_run.add_argument("--replicates", type=int, default=1)
    inspect_run.add_argument("--log-dir", default="inspect_logs")
    inspect_run.add_argument("--manifest", default="inspect_logs/atlas_schedule_manifest.json")
    args = parser.parse_args()
    if args.action == "inspect-run":
        from pathlib import Path
        from .inspect_eval import build_inspect_task, run_inspect
        task, manifest = build_inspect_task(
            args.task_bank,
            Path(args.atlas_file).read_text(encoding="utf-8"),
            Path(args.control_file).read_text(encoding="utf-8"),
            Path(args.alternative_file).read_text(encoding="utf-8"),
            seed=args.seed, replicates=args.replicates,
        )
        logs = run_inspect(
            task, model=args.model, log_dir=args.log_dir,
            manifest=manifest, manifest_path=args.manifest,
        )
        print(json.dumps({
            "model": args.model, "samples": manifest["sample_count"],
            "inspect_log_count": len(logs), "log_dir": args.log_dir,
            "manifest": args.manifest,
        }, indent=2))
    elif args.action == "run":
        adapter = demo if args.adapter == "demo" else openai_compatible
        run_id, count, errors = execute(args, adapter)
        print(json.dumps({"run_id": run_id, "trials": count, "errors": errors,
                          "summary": summary(args.db, run_id)}, indent=2))
    elif args.action == "report":
        print(json.dumps(summary(args.db, args.run_id), indent=2))
    elif args.action == "export-blind":
        export_blind(args.db, args.run_id, args.output)
        print("Wrote " + args.output)
    elif args.action == "export-condition-key":
        export_condition_key(args.db, args.run_id, args.output)
        print("Wrote " + args.output)
    elif args.action == "verify-ledger":
        print(json.dumps(verify_ledger(args.path), indent=2))
    elif args.action == "validate-evidence":
        result = validate_file(args.path)
        print(json.dumps(result, indent=2))
        if not result["valid"]:
            raise SystemExit(1)
    elif args.action == "reference-cycle":
        from .reference_cycle import run_reference_cycle
        result = run_reference_cycle(args.db, args.artifacts, run_id=args.run_id)
        print(json.dumps(result, indent=2))
    else:
        exported = export_run_records(args.db, args.run_id, args.ledger)
        print(json.dumps({"ledger": args.ledger, "exported_records": exported}, indent=2))


if __name__ == "__main__":
    main()
