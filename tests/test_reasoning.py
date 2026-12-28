import unittest

from atlas_research_core.reasoning import analyze_reasoning, compare_reasoning


def trace(trace_id="a", extra_step=False):
    steps = [
        {"id": "derive", "text": "Derive Q from P", "depends_on": ["premise"],
         "source_refs": [], "proposition_key": "Q", "polarity": "affirmed"},
        {"id": "conclusion", "text": "Conclude Q", "depends_on": ["derive"], "source_refs": []},
    ]
    if extra_step:
        steps.append({"id": "unused", "text": "Unused", "depends_on": [], "source_refs": []})
    return {
        "trace_id": trace_id, "task_id": "task-1",
        "model": {"name": trace_id},
        "sources": [{"id": "s1", "kind": "document"}],
        "premises": [{"id": "premise", "text": "P", "source_refs": ["s1"]}],
        "steps": steps, "conclusion_id": "conclusion",
    }


class ReasoningAnalysisTests(unittest.TestCase):
    def test_tracks_source_and_premise_coverage(self):
        result = analyze_reasoning(trace())
        self.assertEqual(result["metrics"]["source_coverage"], 1.0)
        self.assertEqual(result["metrics"]["premise_coverage"], 1.0)
        self.assertEqual(result["metrics"]["inference_depth"], 3)
        self.assertEqual(result["issues"], [])

    def test_detects_missing_sources_and_dangling_dependencies(self):
        item = trace()
        item["steps"][0]["source_refs"] = ["missing"]
        item["steps"][0]["depends_on"] = ["not-a-node"]
        result = analyze_reasoning(item)
        self.assertIn("unresolved_source_references", result["issues"])
        self.assertIn("dangling_dependencies", result["issues"])

    def test_detects_cycles(self):
        item = trace()
        item["steps"][0]["depends_on"] = ["conclusion"]
        result = analyze_reasoning(item)
        self.assertIn("cyclic_dependencies", result["issues"])

    def test_detects_disconnected_nodes_and_ungrounded_nodes(self):
        result = analyze_reasoning(trace(extra_step=True))
        self.assertIn("steps_or_premises_not_used_by_conclusion", result["issues"])
        self.assertIn("ungrounded_nodes", result["issues"])
        self.assertIn("unused", result["diagnostics"]["disconnected_nodes"])

    def test_detects_only_explicit_proposition_conflicts(self):
        item = trace()
        item["steps"].append({
            "id": "deny-q", "text": "Not Q", "depends_on": [],
            "source_refs": [], "proposition_key": "Q", "polarity": "denied",
        })
        result = analyze_reasoning(item)
        self.assertEqual(len(result["diagnostics"]["explicit_contradictions"]), 1)

    def test_rejects_duplicate_ids_and_bad_confidence(self):
        item = trace()
        item["steps"].append(dict(item["steps"][0]))
        with self.assertRaisesRegex(ValueError, "duplicate id"):
            analyze_reasoning(item)
        item = trace()
        item["steps"][0]["confidence"] = 1.5
        with self.assertRaisesRegex(ValueError, "confidence"):
            analyze_reasoning(item)

    def test_comparison_requires_same_task_and_reports_deltas(self):
        left, right = trace("left"), trace("right", extra_step=True)
        result = compare_reasoning(left, right)
        self.assertEqual(result["task_id"], "task-1")
        self.assertEqual(result["right_minus_left"]["disconnected_node_count"], 1)
        right["task_id"] = "different"
        with self.assertRaisesRegex(ValueError, "same task_id"):
            compare_reasoning(left, right)


if __name__ == "__main__":
    unittest.main()
