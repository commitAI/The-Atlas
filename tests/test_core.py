import csv, tempfile, unittest, sqlite3
from pathlib import Path
from argparse import Namespace
from atlas_research_core.runner import load_bank, build_prompt, validate, execute, summary, export_blind
from atlas_research_core.adapters import demo
BASE=Path(__file__).resolve().parents[1]
class CoreTests(unittest.TestCase):
    def test_bank(self): self.assertEqual(len(load_bank(BASE/"task_bank.json")["tasks"]),16)
    def test_conditions(self):
        t=load_bank(BASE/"task_bank.json")["tasks"][0]; f=t["frames"][0]
        self.assertNotIn("ATLAS",build_prompt(t,f,"baseline","ATLAS","CONTROL")); self.assertIn("ATLAS",build_prompt(t,f,"atlas","ATLAS","CONTROL")); self.assertIn("CONTROL",build_prompt(t,f,"active_control","ATLAS","CONTROL"))
    def test_validation(self):
        self.assertEqual(validate({"verdict":"unknown","explanation":"x"})["verdict"],"unknown")
        with self.assertRaises(ValueError): validate({"verdict":"maybe","explanation":"x"})
    def test_run_db_and_blind_export(self):
        with tempfile.TemporaryDirectory() as d:
            a=Namespace(atlas_file=str(BASE/"THE_ATLAS_v0.8.md"),control_file=str(BASE/"active_control.txt"),task_bank=str(BASE/"task_bank.json"),preregistration=str(BASE/"preregistration.json"),db=str(Path(d)/"r.db"),seed=4,replicates=2,adapter="demo",model_label="demo",atlas_version="0.8-draft")
            rid,n,err=execute(a,demo); self.assertEqual(n,16*2*2*3); self.assertEqual(err,0)
            c=sqlite3.connect(a.db); self.assertEqual(c.execute("select count(*) from trials").fetchone()[0],n); c.close()
            self.assertEqual(len(summary(a.db,rid)["conditions"]),3)
            out=Path(d)/"blind.csv"; export_blind(a.db,rid,out)
            with out.open(newline="",encoding="utf-8") as f: rows=list(csv.DictReader(f))
            self.assertEqual(len(rows),n)
            self.assertIn("model_verdict",rows[0])
            self.assertEqual(rows[0]["model_verdict"],"unknown")
            self.assertIn("explanation_for_blinded_review",rows[0])
            self.assertNotIn("condition",rows[0])
            self.assertNotIn("gold_verdict",rows[0])
if __name__=="__main__": unittest.main()
