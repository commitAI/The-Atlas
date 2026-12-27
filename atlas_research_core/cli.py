import argparse
import json
from .runner import execute, summary, export_blind, export_condition_key
from .adapters import demo, openai_compatible
from .ledger import verify_ledger
from .records import export_run_records


def main():
    parser = argparse.ArgumentParser(prog="atlas-research")
    commands = parser.add_subparsers(dest="action", required=True)
    run = commands.add_parser("run", help="run the historical Research Core 1.1.2 pilot")
    run.add_argument("--adapter", choices=["demo", "openai-compatible"], default="demo")
    run.add_argument("--db", default="atlas_rc11.sqlite")
    run.add_argument("--seed", type=int, default=417)
    run.add_argument("--replicates", type=int, default=1)
    run.add_argument("--atlas-file", default="THE_ATLAS_v0.8.md")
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
    export_records = commands.add_parser(
        "export-records", help="export a completed runner execution to linked Atlas research records"
    )
    export_records.add_argument("--db", default="atlas_rc11.sqlite")
    export_records.add_argument("--run-id", required=True)
    export_records.add_argument("--ledger", default="atlas_research.jsonl")
    args = parser.parse_args()
    if args.action == "run":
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
    else:
        exported = export_run_records(args.db, args.run_id, args.ledger)
        print(json.dumps({"ledger": args.ledger, "exported_records": exported}, indent=2))


if __name__ == "__main__":
    main()
