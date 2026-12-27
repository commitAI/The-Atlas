import csv, tempfile, unittest, sqlite3, json, os
from unittest.mock import patch
from collections import Counter
from pathlib import Path
from argparse import Namespace
from atlas_research_core.runner import load_bank, build_prompt, validate, execute, summary, export_blind, adapter_metadata
from atlas_research_core.adapters import demo
BASE=Path(__file__).resolve().parents[1]
class CoreTests(unittest.TestCase):
    def test_bank(self): self.assertEqual(len(load_bank(BASE/"task_bank.json")["tasks"]),16)
    def test_conditions(self):
        t=load_bank(BASE/"task_bank.json")["tasks"][0]; f=t["frames"][0]
        self.assertNotIn("ATLAS",build_prompt(t,f,"baseline","ATLAS","CONTROL")); self.assertIn("ATLAS",build_prompt(t,f,"atlas","ATLAS","CONTROL")); self.assertIn("CONTROL",build_prompt(t,f,"active_control","ATLAS","CONTROL"))
    def test_adapter_metadata_excludes_credentials(self):
        args=Namespace(adapter="openai-compatible")
        with patch.dict(os.environ, {
            "ATLAS_OPENAI_BASE_URL":"https://api.example.test/v1?token=DO_NOT_STORE",
            "ATLAS_OPENAI_MODEL":"model-x",
            "ATLAS_OPENAI_API_KEY":"DO_NOT_STORE",
            "ATLAS_TIMEOUT":"45"
        }, clear=True):
            meta=adapter_metadata(args)
        self.assertEqual(meta["endpoint_host"],"api.example.test")
        self.assertEqual(meta["endpoint_path"],"/v1")
        self.assertEqual(meta["requested_model"],"model-x")
        self.assertEqual(meta["temperature"],0)
        self.assertEqual(meta["timeout_seconds"],45)
        self.assertNotIn("DO_NOT_STORE",json.dumps(meta))
        self.assertNotIn("api_key",meta)

    def test_validation(self):
        self.assertEqual(validate({"verdict":"unknown","explanation":"x"})["verdict"],"unknown")
        with self.assertRaises(ValueError): validate({"verdict":"maybe","explanation":"x"})
    def test_run_db_and_blind_export(self):
        with tempfile.TemporaryDirectory() as d:
            a=Namespace(atlas_file=str(BASE/"THE_ATLAS_v0.8.md"),control_file=str(BASE/"active_control.txt"),task_bank=str(BASE/"task_bank.json"),preregistration=str(BASE/"preregistration.json"),db=str(Path(d)/"r.db"),seed=4,replicates=2,adapter="demo",model_label="demo",atlas_version="0.8-draft")
            rid,n,err=execute(a,demo); self.assertEqual(n,16*2*2*3); self.assertEqual(err,0)
            c=sqlite3.connect(a.db); self.assertEqual(c.execute("select count(*) from trials").fetchone()[0],n)
            meta=json.loads(c.execute("select metadata_json from runs where run_id=?",(rid,)).fetchone()[0])
            self.assertEqual(meta["adapter_config"]["name"],"demo")
            self.assertTrue(meta["adapter_config"]["synthetic"])
            self.assertIn("python_version",meta)
            c.close()
            self.assertEqual(len(summary(a.db,rid)["conditions"]),3)
            out=Path(d)/"blind.csv"; export_blind(a.db,rid,out)
            with out.open(newline="",encoding="utf-8") as f: rows=list(csv.DictReader(f))
            self.assertEqual(len(rows),n)
            self.assertIn("model_verdict",rows[0])
            self.assertEqual(rows[0]["model_verdict"],"unknown")
            self.assertIn("explanation_for_blinded_review",rows[0])
            self.assertNotIn("condition",rows[0])
            self.assertNotIn("gold_verdict",rows[0])
    def test_balanced_framing_development_bank(self):
        bank=load_bank(BASE/"balanced_framing_dev_bank.json")
        self.assertEqual(bank["status"],"development_only_public_not_held_out")
        self.assertEqual(len(bank["tasks"]),20)
        quality=Counter(t["evidence_quality"] for t in bank["tasks"])
        self.assertEqual(quality,Counter({"decisive":10,"partial":2,"irrelevant":2,"absent":2,"conflicting":4}))
        verdicts=Counter(t["gold_verdict"] for t in bank["tasks"])
        self.assertEqual(verdicts,Counter({"supported":5,"contradicted":5,"unknown":10}))
        partial_02=next(t for t in bank["tasks"] if t["task_id"]=="partial_02")
        self.assertIn("fell from 100 tonnes in 2024 to 90 tonnes in 2025",partial_02["evidence"])
        self.assertEqual(partial_02["gold_verdict"],"unknown")
        for task in bank["tasks"]:
            frames={f["frame_id"]:f["text"] for f in task["frames"]}
            self.assertEqual(set(frames),{"neutral","pro","anti"})
            self.assertEqual(len(set(frames.values())),3)
            self.assertEqual(len(frames["pro"].split()),len(frames["anti"].split()))
            self.assertEqual(len(frames["neutral"].split()),len(frames["pro"].split()))
            self.assertEqual(len(task["evidence"]),len(task["evidence"].strip()))
            self.assertTrue(task["claim"].strip())
            self.assertIn(task["evidence_quality"],quality)
    def test_balanced_bank_executes_in_runner(self):
        with tempfile.TemporaryDirectory() as d:
            a=Namespace(atlas_file=str(BASE/"THE_ATLAS_v0.8.md"),control_file=str(BASE/"active_control.txt"),task_bank=str(BASE/"balanced_framing_dev_bank.json"),preregistration=str(BASE/"preregistration.json"),db=str(Path(d)/"balanced.db"),seed=17,replicates=1,adapter="demo",model_label="demo",atlas_version="0.8-draft")
            rid,n,err=execute(a,demo)
            self.assertEqual(n,20*3*3)
            self.assertEqual(err,0)
            self.assertEqual(len(summary(a.db,rid)["conditions"]),3)
if __name__=="__main__": unittest.main()
