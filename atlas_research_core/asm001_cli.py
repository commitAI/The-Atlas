"""CLI for the ASM-001 manual participant workflow."""
import argparse
import json
from . import asm001


def main():
    parser = argparse.ArgumentParser(prog="atlas-asm001")
    commands = parser.add_subparsers(dest="action", required=True)
    init = commands.add_parser("init")
    init.add_argument("--participant", required=True)
    init.add_argument("--condition", choices=asm001.CONDITIONS, required=True)
    init.add_argument("--seed", type=int, default=417)
    init.add_argument("--run-dir", required=True)
    nxt = commands.add_parser("next")
    nxt.add_argument("--run-dir", required=True)
    submit = commands.add_parser("submit")
    submit.add_argument("--run-dir", required=True)
    submit.add_argument("--response", required=True)
    rpt = commands.add_parser("report")
    rpt.add_argument("--run-dir", required=True)
    args = parser.parse_args()
    if args.action == "init":
        result = asm001.init_run(args.run_dir, args.participant, args.condition, args.seed)
    elif args.action == "next":
        print(asm001.next_prompt(args.run_dir))
        return
    elif args.action == "submit":
        with open(args.response, encoding="utf-8") as stream:
            result = asm001.submit_response(args.run_dir, json.load(stream))
    else:
        result = asm001.report(args.run_dir)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
