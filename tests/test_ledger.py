import json
import tempfile
import unittest
from pathlib import Path

from atlas_research_core.ledger import (
    append_record, calculate_record_hash, verify_ledger, validate_record,
)


def sample(record_id="question-001"):
    return {
        "schema_version": "1.0",
        "record_id": record_id,
        "record_type": "question",
        "created_utc": "2026-12-27T12:00:00Z",
        "title": "Does the intervention transfer?",
        "summary": "A synthetic example research question.",
        "content": {"question": "Does the intervention transfer to an unseen task family?"},
        "provenance": {
            "contributor": "test fixture",
            "origin": "synthetic test data",
            "ai_assistance": "none",
            "repository_commit": None,
            "artifact_hashes": [],
            "source_urls": [],
        },
        "limitations": ["Synthetic fixture; not empirical evidence."],
        "relations": [],
    }


class LedgerTests(unittest.TestCase):
    def test_validate_and_hash_link_records(self):
        with tempfile.TemporaryDirectory() as directory:
            path = str(Path(directory) / "research.jsonl")
            first = append_record(path, sample())
            second_input = sample("hypothesis-001")
            second_input["record_type"] = "hypothesis"
            second_input["relations"] = [{
                "relation": "depends_on",
                "target_record_id": first["record_id"],
                "target_record_hash": first["record_hash"],
            }]
            second = append_record(path, second_input)
            self.assertIsNone(first["previous_record_hash"])
            self.assertEqual(second["previous_record_hash"], first["record_hash"])
            result = verify_ledger(path)
            self.assertTrue(result["valid"])
            self.assertEqual(result["records"], 2)
            self.assertEqual(result["head_hash"], second["record_hash"])

    def test_detects_content_tampering(self):
        with tempfile.TemporaryDirectory() as directory:
            path = str(Path(directory) / "research.jsonl")
            append_record(path, sample())
            rows = Path(path).read_text(encoding="utf-8").splitlines()
            item = json.loads(rows[0])
            item["summary"] = "tampered"
            Path(path).write_text(json.dumps(item) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "record_hash mismatch"):
                verify_ledger(path)

    def test_detects_reordering_and_duplicate_ids(self):
        with tempfile.TemporaryDirectory() as directory:
            path = str(Path(directory) / "research.jsonl")
            append_record(path, sample())
            append_record(path, sample("question-002"))
            rows = Path(path).read_text(encoding="utf-8").splitlines()
            Path(path).write_text("\n".join(reversed(rows)) + "\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                verify_ledger(path)

    def test_rejects_missing_limitations_and_naive_timestamp(self):
        bad = sample()
        bad["limitations"] = []
        with self.assertRaises(ValueError):
            validate_record(bad)
        bad = sample()
        bad["created_utc"] = "2026-12-27T12:00:00"
        with self.assertRaisesRegex(ValueError, "offset-aware"):
            validate_record(bad)

    def test_rejects_duplicate_record_id(self):
        with tempfile.TemporaryDirectory() as directory:
            path = str(Path(directory) / "research.jsonl")
            append_record(path, sample())
            with self.assertRaisesRegex(ValueError, "already exists"):
                append_record(path, sample())

    def test_hash_is_deterministic(self):
        item = sample()
        self.assertEqual(calculate_record_hash(item), calculate_record_hash(dict(reversed(list(item.items())))))


if __name__ == "__main__":
    unittest.main()
