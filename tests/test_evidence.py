import unittest
from atlas_research_core.evidence import validate_assessment


def assessment(status="documented"):
    evidence = [{"type": "source", "reference": "README.md@abc123", "description": "Claim is stated in the README."}]
    if status in ("inspected", "executed", "tested", "reproduced", "validated"):
        evidence.append({"type": "inspection", "reference": "source review", "description": "Inspected the referenced implementation.", "reviewer": "reviewer-b", "inspected_at": "2026-12-28T12:00:00Z"})
    if status in ("executed", "tested", "reproduced", "validated"):
        evidence.append({"type": "execution", "reference": "terminal log", "description": "Ran the stated command.", "command": "python -m package", "environment": "Python 3.12, Linux", "exit_code": 0, "executed_at": "2026-12-28T12:01:00Z"})
    if status in ("tested", "reproduced", "validated"):
        evidence.append({"type": "test", "reference": "CI run 123", "description": "Automated test suite passed.", "test_command": "python -m unittest discover -s tests -v", "passed": 12, "failed": 0, "commit": "abc123"})
    if status in ("reproduced", "validated"):
        evidence.append({"type": "replication", "reference": "independent report", "description": "Independent team repeated the protocol.", "independent": True, "replicator": "team-c", "environment": "Separate machine and session"})
    if status == "validated":
        evidence.append({"type": "validation", "reference": "review report", "description": "Independent evaluation against preregistered criteria.", "independent_evaluator": True, "evaluator": "reviewer-d", "criteria": "Preregistered success criteria v1", "validated_scope": "The stated narrow claim only", "result": "Criteria met"})
    return {"claim_id": "claim-001", "claim": "The example software passes its test suite.", "scope": "Commit abc123, Python 3.12", "status": status, "claim_originator": "team-atlas", "assessed_by": "reviewer-a", "assessed_at": "2026-12-28T12:05:00Z", "repository_commit": "abc123", "evidence": evidence, "limitations": ["Metadata is not independent authentication."]}


class EvidenceAssessmentTests(unittest.TestCase):
    def test_each_status_passes_with_required_evidence(self):
        for status in ("documented", "inspected", "executed", "tested", "reproduced", "validated"):
            with self.subTest(status=status):
                self.assertEqual(validate_assessment(assessment(status)), [])

    def test_documented_claim_cannot_be_promoted_to_tested(self):
        errors = validate_assessment(assessment("documented") | {"status": "tested"})
        self.assertTrue(any("requires at least one 'execution'" in error for error in errors))
        self.assertTrue(any("requires at least one 'test'" in error for error in errors))

    def test_failed_tests_block_tested_status(self):
        item = assessment("tested")
        next(x for x in item["evidence"] if x["type"] == "test")["failed"] = 1
        self.assertIn("test evidence requires failed = 0", validate_assessment(item))

    def test_same_person_cannot_claim_independent_replication(self):
        item = assessment("reproduced")
        next(x for x in item["evidence"] if x["type"] == "replication")["replicator"] = "team-atlas"
        self.assertIn("replicator must differ from the claim originator for independent reproduction", validate_assessment(item))

    def test_validation_requires_independent_evaluator(self):
        item = assessment("validated")
        next(x for x in item["evidence"] if x["type"] == "validation")["independent_evaluator"] = False
        self.assertIn("validation evidence must explicitly identify an independent evaluator", validate_assessment(item))

    def test_claim_originator_cannot_validate_own_claim(self):
        item = assessment("validated")
        next(x for x in item["evidence"] if x["type"] == "validation")["evaluator"] = "team-atlas"
        self.assertIn("validation evaluator must differ from the claim originator", validate_assessment(item))

    def test_naive_timestamp_is_rejected(self):
        item = assessment()
        item["assessed_at"] = "2026-12-28T12:05:00"
        self.assertIn("assessed_at must be an offset-aware ISO-8601 timestamp", validate_assessment(item))

    def test_empty_limitations_are_rejected(self):
        item = assessment()
        item["limitations"] = []
        self.assertIn("limitations must be a non-empty array of explicit statements", validate_assessment(item))


if __name__ == "__main__":
    unittest.main()
