import argparse, json
from .runner import execute, summary, export_blind, export_condition_key
from .adapters import demo, openai_compatible

def main():
    p=argparse.ArgumentParser(prog="atlas-research"); sub=p.add_subparsers(dest="action",required=True)
    r=sub.add_parser("run"); r.add_argument("--adapter",choices=["demo","openai-compatible"],default="demo"); r.add_argument("--db",default="atlas_rc11.sqlite"); r.add_argument("--seed",type=int,default=417); r.add_argument("--replicates",type=int,default=1); r.add_argument("--atlas-file",default="THE_ATLAS_v0.8.md"); r.add_argument("--atlas-version",default="0.8-draft"); r.add_argument("--control-file",default="active_control.txt"); r.add_argument("--task-bank",default="task_bank.json"); r.add_argument("--preregistration",default="preregistration.json"); r.add_argument("--model-label",default="unspecified")
    s=sub.add_parser("report"); s.add_argument("--db",default="atlas_rc11.sqlite"); s.add_argument("--run-id",required=True)
    e=sub.add_parser("export-blind"); e.add_argument("--db",default="atlas_rc11.sqlite"); e.add_argument("--run-id",required=True); e.add_argument("--output",default="blind_review.csv")
    k=sub.add_parser("export-condition-key"); k.add_argument("--db",default="atlas_rc11.sqlite"); k.add_argument("--run-id",required=True); k.add_argument("--output",default="condition_key_RESTRICT_ACCESS.csv")
    a=p.parse_args()
    if a.action=="run":
        fn=demo if a.adapter=="demo" else openai_compatible; rid,n,err=execute(a,fn)
        print(json.dumps({"run_id":rid,"trials":n,"errors":err,"summary":summary(a.db,rid)},indent=2))
    elif a.action=="report": print(json.dumps(summary(a.db,a.run_id),indent=2))
    elif a.action=="export-blind": export_blind(a.db,a.run_id,a.output); print("Wrote "+a.output)
    else: export_condition_key(a.db,a.run_id,a.output); print("Wrote restricted condition key "+a.output)
if __name__=="__main__": main()
