import csv, tempfile, unittest, sqlite3, json, os
from unittest.mock import patch
from collections import Counter
from pathlib import Path
from argparse import Namespace
from atlas_research_core.runner import (
    load_bank, build_prompt, validate, execute, summary, export_blind,
    export_condition_key, adapter_metadata, init_db, _usage_counts
)
from atlas_research_core.adapters import demo
BASE=Path(__file__).resolve().parents[1]

class CoreTests(unittest.TestCase):
    def test_bank(self):
        self.assertEqual(len(load_bank(BASE/"task_bank.json")["tasks"]),16)

    def test_conditions(self):
        t=load_bank(BASE/"task_bank.json")["tasks"][0]; f=t["frames"][0]
        self.assertNotIn("ATLAS",build_prompt(t,f,"baseline","ATLAS","CONTROL"))
        self.assertIn("ATLAS",build_prompt(t,f,"atlas","ATLAS","CONTROL"))
        self.assertIn("CONTROL",build_prompt(t,f,"active_control","ATLAS","CONTROL"))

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

    def test_usage_normalization(self):
        self.assertEqual(_usage_counts({"prompt_tokens":12,"completion_tokens":7}),(12,7))
        self.assertEqual(_usage_counts({"input_tokens":9,"output_tokens":4}),(9,4))
        self.assertEqual(_usage_counts(None),(None,None))
        self.assertEqual(_usage_counts({"prompt_tokens":"12"}),(None,None))

    def test_existing_database_migration(self):
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/"old.db"); c=sqlite3.connect(db)
            c.executescript("""
            CREATE TABLE runs(run_id TEXT PRIMARY KEY,started_utc TEXT,adapter TEXT,model_label TEXT,seed INTEGER,replicates INTEGER,atlas_sha256 TEXT,atlas_version TEXT,control_sha256 TEXT,task_bank_sha256 TEXT,prereg_sha256 TEXT,metadata_json TEXT);
            CREATE TABLE trials(trial_id TEXT PRIMARY KEY,run_id TEXT,task_id TEXT,condition TEXT,frame_id TEXT,replicate INTEGER,order_index INTEGER,blind_id TEXT,prompt_sha256 TEXT,prompt TEXT,response_json TEXT,verdict TEXT,correct INTEGER,valid INTEGER,latency_ms INTEGER,usage_json TEXT,error TEXT);
            INSERT INTO runs(run_id) VALUES ('old-run');
            """)
            init_db(c)
            cols={row[1] for row in c.execute("PRAGMA table_info(trials)")}
            self.assertTrue({"returned_model","provider_request_id","input_tokens","output_tokens"}.issubset(cols))
            self.assertEqual(c.execute("SELECT run_id FROM runs").fetchone()[0],"old-run")
            c.close()

    def test_validation(self):
        self.assertEqual(validate({"verdict":"unknown","explanation":"x"})["verdict"],"unknown")
        with self.assertRaises(ValueError):
            validate({"verdict":"maybe","explanation":"x"})

    def _args(self, db, bank="task_bank.json", seed=4, replicates=2):
        return Namespace(
            atlas_file=str(BASE/"THE_ATLAS_v0.8.md"),
            control_file=str(BASE/"active_control.txt"),
            task_bank=str(BASE/bank),
            preregistration=str(BASE/"preregistration.json"),
            db=str(db),seed=seed,replicates=replicates,adapter="demo",
            model_label="demo",atlas_version="0.8-draft"
        )

    def test_run_db_and_blind_export(self):
        with tempfile.TemporaryDirectory() as d:
            a=self._args(Path(d)/"r.db")
            rid,n,err=execute(a,demo)
            self.assertEqual(n,16*2*2*3); self.assertEqual(err,0)
            c=sqlite3.connect(a.db)
            self.assertEqual(c.execute("select count(*) from trials").fetchone()[0],n)
            meta=json.loads(c.execute("select metadata_json from runs where run_id=?",(rid,)).fetchone()[0])
            self.assertEqual(meta["adapter_config"]["name"],"demo")
            self.assertTrue(meta["adapter_config"]["synthetic"])
            self.assertIn("python_version",meta)
            self.assertEqual(len(meta["schedule_sha256"]),64)
            trial_rows=c.execute("select blind_id,condition,task_id,frame_id,replicate,order_index,returned_model from trials where run_id=? order by order_index",(rid,)).fetchall()
            self.assertTrue(all(row[0].startswith("B") and row[6]=="demo" for row in trial_rows))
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
            self.assertNotIn("correct",rows[0])
            key=Path(d)/"condition-key.csv"; export_condition_key(a.db,rid,key)
            with key.open(newline="",encoding="utf-8") as f: key_rows=list(csv.DictReader(f))
            self.assertEqual(len(key_rows),n)
            self.assertEqual(set(key_rows[0]),{"blind_id","condition"})
            self.assertNotIn("condition",rows[0])

    def test_provider_usage_and_request_metadata_are_persisted(self):
        with tempfile.TemporaryDirectory() as d:
            args=self._args(Path(d)/"usage.db",seed=22,replicates=1)
            def fake_adapter(prompt):
                return {"verdict":"unknown","explanation":"test response","model":"provider-model-revision",
                        "provider_request_id":"req-test-123",
                        "usage":{"prompt_tokens":123,"completion_tokens":17}}
            rid,n,err=execute(args,fake_adapter)
            self.assertEqual(err,0)
            c=sqlite3.connect(args.db)
            row=c.execute("SELECT returned_model,provider_request_id,input_tokens,output_tokens,usage_json FROM trials WHERE run_id=? LIMIT 1",(rid,)).fetchone()
            c.close()
            self.assertEqual(row[:4],("provider-model-revision","req-test-123",123,17))
            self.assertEqual(json.loads(row[4]),{"prompt_tokens":123,"completion_tokens":17})

    def test_seed_reproduces_assignment_and_blind_ids(self):
        with tempfile.TemporaryDirectory() as d:
            def run(db):
                args=self._args(db,seed=991,replicates=1)
                rid,_,_=execute(args,demo)
                c=sqlite3.connect(db)
                rows=c.execute("select task_id,condition,frame_id,replicate,order_index,blind_id from trials where run_id=? order by order_index",(rid,)).fetchall()
                metadata=json.loads(c.execute("select metadata_json from runs where run_id=?",(rid,)).fetchone()[0])
                c.close()
                return rows,metadata["schedule_sha256"]
            first=run(Path(d)/"a.db"); second=run(Path(d)/"b.db")
            self.assertEqual([r[:5] for r in first[0]],[r[:5] for r in second[0]])
            self.assertEqual(first[1],second[1])
            self.assertTrue(set(r[5] for r in first[0]).isdisjoint(set(r[5] for r in second[0])))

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
            a=self._args(Path(d)/"balanced.db",bank="balanced_framing_dev_bank.json",seed=17,replicates=1)
            rid,n,err=execute(a,demo)
            self.assertEqual(n,20*3*3)
            self.assertEqual(err,0)
            self.assertEqual(len(summary(a.db,rid)["conditions"]),3)

if __name__=="__main__":
    unittest.main()
