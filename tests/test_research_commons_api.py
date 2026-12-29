import base64
import http.client
import json
import tempfile
import threading
import unittest
from unittest.mock import patch
from http.server import ThreadingHTTPServer

from atlas_research_core.agent_platform import AgentAPI
from atlas_research_core.artifact_store import FileArtifactStore


class SharedResearchAPItests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        tokens = {
            "agent-a": {"token": "agent-a-secret-123456", "roles": ["coordinator", "reader"]},
            "agent-b": {"token": "agent-b-secret-123456", "roles": ["worker", "reader"]},
            "reader": {"token": "reader-secret-1234567", "roles": ["reader"]},
            "evaluator": {"token": "evaluator-secret-1234567", "roles": ["evaluator", "reader"]},
        }
        api = AgentAPI(self.temp.name + "/atlas.sqlite", tokens,
                        artifact_store=FileArtifactStore(self.temp.name + "/artifacts"))
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), api.handler())
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.conn = http.client.HTTPConnection("127.0.0.1", self.server.server_port)

    def tearDown(self):
        self.conn.close()
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        self.temp.cleanup()

    def request(self, method, path, payload=None, agent="agent-a", token="agent-a-secret-123456"):
        headers = {"Content-Type": "application/json", "Authorization": "Bearer " + token, "X-Atlas-Agent": agent}
        self.conn.request(method, path, body=json.dumps(payload) if payload is not None else None, headers=headers)
        response = self.conn.getresponse()
        raw = response.read()
        return response.status, json.loads(raw)

    def test_two_agents_contribute_and_reader_retrieves_shared_records(self):
        first = {"record_type": "question", "title": "Question", "summary": "A shared question",
                 "content": {"question": "What should be tested?"}, "limitations": ["Not tested yet."]}
        status, created = self.request("POST", "/v1/research/records", first)
        self.assertEqual(status, 201)
        record_id = created["record"]["record_id"]
        critique = {"record_type": "critique", "title": "Challenge", "summary": "A second agent challenges it",
                    "content": {"challenge": "What evidence would falsify this?"},
                    "limitations": ["This is a critique, not a test."],
                    "relations": [{"relation": "contradicts", "target_record_id": record_id}]}
        status, second = self.request("POST", "/v1/research/records", critique,
                                      agent="agent-b", token="agent-b-secret-123456")
        self.assertEqual(status, 201)
        self.assertEqual(second["record"]["provenance"]["contributor"], "agent-b")
        status, listed = self.request("GET", "/v1/research/records", agent="reader",
                                      token="reader-secret-1234567")
        self.assertEqual(status, 200)
        self.assertEqual(len(listed["records"]), 2)
        status, fetched = self.request("GET", "/v1/research/records/" + record_id,
                                       agent="reader", token="reader-secret-1234567")
        self.assertEqual(status, 200)
        self.assertEqual(fetched["record"]["record_id"], record_id)


    def test_research_lifecycle_automatically_becomes_shared_body_of_work(self):
        status, created = self.request("POST", "/v1/research/objectives", {
            "title": "Reproducibility check",
            "objective": "Test whether a second agent can reproduce a bounded model result.",
            "baseline_spec": {"prompt": "Return the word atlas."},
            "max_iterations": 2,
            "max_experiments": 3,
        })
        self.assertEqual(status, 201)
        self.assertTrue(created["question_record_id"])
        self.assertTrue(created["protocol_record_id"])

        status, claim = self.request("POST", "/v1/research/claim", {},
                                     agent="agent-b", token="agent-b-secret-123456")
        self.assertEqual(status, 200)
        experiment_id = claim["experiment"]["id"]
        status, submitted = self.request("POST", f"/v1/research/experiments/{experiment_id}/results",
            {"result": {"answer": "atlas", "artifact_refs": []}},
            agent="agent-b", token="agent-b-secret-123456")
        self.assertEqual(status, 202)
        self.assertTrue(submitted["research_record_id"])

        status, lease = self.request("POST", "/v1/research/evaluations/claim", {},
                                     agent="evaluator", token="evaluator-secret-1234567")
        self.assertEqual(status, 200)
        status, evaluated = self.request("POST", f"/v1/research/experiments/{experiment_id}/evaluation",
            {"decision": "accept", "evidence": {"reproduced": True}},
            agent="evaluator", token="evaluator-secret-1234567")
        self.assertEqual(status, 200)
        self.assertTrue(evaluated["research_record_id"])

        status, corpus = self.request("GET", "/v1/research/records", agent="reader",
                                      token="reader-secret-1234567")
        self.assertEqual(status, 200)
        kinds = [item["record"]["record_type"] for item in corpus["records"]]
        self.assertEqual(kinds, ["question", "protocol", "execution", "decision"])
        contributors = [item["record"]["provenance"]["contributor"] for item in corpus["records"]]
        self.assertEqual(contributors, ["agent-a", "agent-a", "agent-b", "evaluator"])
        status, objective_state = self.request(
            "GET", "/v1/research/objectives/" + created["objective_id"],
            agent="reader", token="reader-secret-1234567")
        self.assertEqual(status, 200)
        self.assertEqual(len(objective_state["research_records"]), 4)
        status, search_results = self.request(
            "GET", "/v1/research/search?q=worker+result",
            agent="reader", token="reader-secret-1234567")
        self.assertEqual(status, 200)
        self.assertTrue(any(item["record"]["record_type"] == "execution"
                            for item in search_results["records"]))
        status, verified = self.request("GET", "/v1/research/records/verify", agent="reader",
                                        token="reader-secret-1234567")
        self.assertEqual(status, 200)
        self.assertTrue(verified["valid"])

    def test_agent_cannot_challenge_its_own_hypothesis(self):
        hypothesis = {
            "record_type": "hypothesis", "title": "Hypothesis",
            "summary": "A falsifiable claim",
            "content": {"claim": "A claim", "prediction": "A prediction",
                        "falsification_criteria": "A refutation criterion"},
            "limitations": ["Not tested."], "relations": [],
        }
        status, created = self.request("POST", "/v1/research/records", hypothesis)
        self.assertEqual(status, 201)
        hypothesis_id = created["record"]["record_id"]
        challenge = {
            "record_type": "critique", "title": "Self challenge",
            "summary": "Challenge to own hypothesis",
            "content": {"target_hypothesis_record_id": hypothesis_id,
                        "challenge": "An alternative explanation"},
            "limitations": ["Not independently reviewed."],
            "relations": [{"relation": "contradicts", "target_record_id": hypothesis_id}],
        }
        status, rejected = self.request("POST", "/v1/research/records", challenge)
        self.assertEqual(status, 400)
        self.assertIn("cannot challenge its own hypothesis", rejected["error"])

        status, accepted = self.request(
            "POST", "/v1/research/records", challenge,
            agent="agent-b", token="agent-b-secret-123456")
        self.assertEqual(status, 201)
        self.assertIn("not established", accepted["record"]["provenance"]["independence_status"])

    def test_replication_requires_separate_execution_with_verified_artifact_and_remains_unverified(self):
        hypothesis = {
            "record_type": "hypothesis", "title": "Replication target",
            "summary": "A claim to test",
            "content": {"claim": "The intervention improves accuracy",
                        "prediction": "Accuracy increases",
                        "falsification_criteria": "No increase on held-out tasks"},
            "limitations": ["Initial claim."], "relations": [],
        }
        status, created_hypothesis = self.request(
            "POST", "/v1/research/records", hypothesis)
        self.assertEqual(status, 201)
        hypothesis_id = created_hypothesis["record"]["record_id"]

        status, objective = self.request("POST", "/v1/research/objectives", {
            "title": "Independent execution",
            "objective": "Run a separate experiment for the replication claim.",
            "baseline_spec": {"prompt": "Return the word atlas."},
            "max_iterations": 1, "max_experiments": 1,
        })
        self.assertEqual(status, 201)
        status, claim = self.request(
            "POST", "/v1/research/claim", {},
            agent="agent-b", token="agent-b-secret-123456")
        self.assertEqual(status, 200)
        experiment_id = claim["experiment"]["id"]

        evidence_bytes = b"raw replication output"
        status, artifact = self.request(
            "POST", "/v1/artifacts",
            {"data_base64": base64.b64encode(evidence_bytes).decode("ascii"),
             "content_type": "text/plain"},
            agent="agent-b", token="agent-b-secret-123456")
        self.assertEqual(status, 201)
        status, submitted = self.request(
            "POST", f"/v1/research/experiments/{experiment_id}/results",
            {"result": {"answer": "atlas", "artifact_refs": [artifact["sha256"]]}},
            agent="agent-b", token="agent-b-secret-123456")
        self.assertEqual(status, 202)
        execution_id = submitted["research_record_id"]

        replication = {
            "record_type": "replication", "title": "Replication claim: replicated",
            "summary": "Agent-reported replication outcome: replicated",
            "content": {
                "target_hypothesis_record_id": hypothesis_id,
                "execution_record_id": execution_id,
                "outcome": "replicated",
                "claim_status": "agent_reported",
                "verification_status": "unverified",
                "protocol": {"prompt": "Return the word atlas."},
                "evidence": {"observed": "atlas"}, "deviations": [],
            },
            "limitations": ["Evidence linkage is not scientific verification."],
            "relations": [
                {"relation": "replicates", "target_record_id": hypothesis_id},
                {"relation": "depends_on", "target_record_id": execution_id},
            ],
            "provenance": {"origin": "API replication test"},
        }
        status, rejected_self = self.request(
            "POST", "/v1/research/records", replication)
        self.assertEqual(status, 400)
        self.assertIn("cannot replicate its own hypothesis", rejected_self["error"])

        status, accepted = self.request(
            "POST", "/v1/research/records", replication,
            agent="agent-b", token="agent-b-secret-123456")
        self.assertEqual(status, 201)
        record = accepted["record"]
        self.assertEqual(record["content"]["evidence_status"],
                         "execution_artifacts_present_and_hash_verified")
        self.assertEqual(record["content"]["verification_status"], "unverified")
        self.assertIn("provider, model, operator", record["provenance"]["independence_status"])
        self.assertEqual(record["provenance"]["contributor"], "agent-b")

    def test_replication_rejects_execution_without_preserved_artifacts(self):
        status, hypothesis = self.request("POST", "/v1/research/records", {
            "record_type": "hypothesis", "title": "Hypothesis",
            "summary": "A claim", "content": {"claim": "A claim"},
            "limitations": ["Not tested."], "relations": [],
        })
        self.assertEqual(status, 201)
        hypothesis_id = hypothesis["record"]["record_id"]
        status, objective = self.request("POST", "/v1/research/objectives", {
            "title": "No-artifact execution",
            "objective": "Ensure a replication claim cannot cite an execution without raw artifacts.",
            "baseline_spec": {"prompt": "Return atlas."},
            "max_iterations": 1, "max_experiments": 1,
        })
        self.assertEqual(status, 201)
        status, claim = self.request(
            "POST", "/v1/research/claim", {},
            agent="agent-b", token="agent-b-secret-123456")
        self.assertEqual(status, 200)
        experiment_id = claim["experiment"]["id"]
        status, submitted = self.request(
            "POST", f"/v1/research/experiments/{experiment_id}/results",
            {"result": {"answer": "atlas", "artifact_refs": []}},
            agent="agent-b", token="agent-b-secret-123456")
        self.assertEqual(status, 202)
        execution_id = submitted["research_record_id"]
        replication = {
            "record_type": "replication", "title": "Replication claim",
            "summary": "Agent-reported outcome",
            "content": {"target_hypothesis_record_id": hypothesis_id,
                        "execution_record_id": execution_id, "outcome": "replicated"},
            "limitations": ["No raw evidence."],
            "relations": [
                {"relation": "replicates", "target_record_id": hypothesis_id},
                {"relation": "depends_on", "target_record_id": execution_id},
            ],
        }
        status, rejected = self.request(
            "POST", "/v1/research/records", replication,
            agent="agent-b", token="agent-b-secret-123456")
        self.assertEqual(status, 400)
        self.assertIn("preserved evidence artifacts", rejected["error"])

    def test_replication_rejects_unlinked_execution_reference(self):
        hypothesis = {
            "record_type": "hypothesis", "title": "Hypothesis",
            "summary": "A claim", "content": {"claim": "A claim"},
            "limitations": ["Not tested."], "relations": [],
        }
        status, created = self.request("POST", "/v1/research/records", hypothesis)
        self.assertEqual(status, 201)
        replication = {
            "record_type": "replication", "title": "Replication claim",
            "summary": "Claimed result",
            "content": {"target_hypothesis_record_id": created["record"]["record_id"],
                        "execution_record_id": "missing-execution", "outcome": "replicated"},
            "limitations": ["Not verified."],
            "relations": [
                {"relation": "replicates", "target_record_id": created["record"]["record_id"]},
                {"relation": "depends_on", "target_record_id": "missing-execution"},
            ],
        }
        status, rejected = self.request(
            "POST", "/v1/research/records", replication,
            agent="agent-b", token="agent-b-secret-123456")
        self.assertEqual(status, 404)
        self.assertIn("research record not found", rejected["error"])


    @patch("atlas_research_core.agent_platform.provider_from_env")
    def test_coordinator_reconciles_budget_through_persisted_provider_capability(self, provider_factory):
        status, objective = self.request("POST", "/v1/research/objectives", {
            "title": "Provider-neutral billing",
            "objective": "Reconcile authoritative cost through the provider capability.",
            "baseline_spec": {"prompt": "bounded request"},
            "max_iterations": 1, "max_experiments": 1,
            "max_cost_usd": "1.00", "max_request_cost_usd": "0.40",
        })
        self.assertEqual(status, 201)
        status, claimed = self.request(
            "POST", "/v1/research/claim", {},
            agent="agent-b", token="agent-b-secret-123456")
        self.assertEqual(status, 200)
        experiment = claimed["experiment"]
        experiment_id = experiment["id"]
        attempt_id = experiment["provider_attempt"]["attempt_id"]
        status, dispatched = self.request(
            "POST", f"/v1/research/experiments/{experiment_id}/dispatch", {
                "attempt_id": attempt_id, "provider": "test-billing-provider",
                "request_fingerprint": "a" * 64,
            }, agent="agent-b", token="agent-b-secret-123456")
        self.assertEqual(status, 200)
        self.assertEqual(dispatched["provider_attempt"]["provider"], "test-billing-provider")
        status, submitted = self.request(
            "POST", f"/v1/research/experiments/{experiment_id}/results", {
                "result": {
                    "execution_status": "completed",
                    "provider_provenance": {
                        "provider": "test-billing-provider", "request_id": "request-77",
                    },
                },
            }, agent="agent-b", token="agent-b-secret-123456")
        self.assertEqual(status, 202)

        class BillingProvider:
            name = "test-billing-provider"
            def reconcile_cost(self, provenance, attempt, operator_reference=None):
                return {
                    "provider": self.name, "authoritative": True,
                    "cost_usd": "0.125",
                    "cost_source": "test-provider.billing-api",
                    "provider_reference": "billing-record-77",
                    "request_id": "request-77",
                    "attempt_id": attempt["attempt_id"],
                }

        provider_factory.return_value = BillingProvider()
        status, reconciled = self.request(
            "POST", f"/v1/research/experiments/{experiment_id}/reconcile", {})
        self.assertEqual(status, 200)
        self.assertEqual(reconciled["evidence"]["provider"], "test-billing-provider")
        self.assertEqual(reconciled["reservation"]["actual_cost_usd"], "0.125000")
        self.assertEqual(reconciled["reservation"]["status"], "settled")

    def test_reader_cannot_contribute(self):
        status, _ = self.request("POST", "/v1/research/records", {
            "record_type": "question", "title": "No", "summary": "No",
            "content": {}, "limitations": ["No"],
        }, agent="reader", token="reader-secret-1234567")
        self.assertEqual(status, 403)


    def test_authenticated_agents_extend_one_durable_research_investigation(self):
        """Exercise discovery, hypothesis, challenge, evidence, synthesis and follow-up over HTTP.

        All contributions are deterministic fixtures. Separate credentials prove
        API attribution and access control, not independent model reasoning.
        """
        def contribute(agent, token, kind, title, summary, content, relations=None):
            payload = {
                "record_type": kind,
                "title": title,
                "summary": summary,
                "content": content,
                "limitations": [
                    "Deterministic integration-test fixture; not empirical evidence.",
                    "Distinct API identities do not establish independent reasoning.",
                ],
                "relations": relations or [],
                "provenance": {"origin": "authenticated multi-agent API integration test"},
            }
            status, result = self.request(
                "POST", "/v1/research/records", payload, agent=agent, token=token,
            )
            self.assertEqual(status, 201, result)
            self.assertEqual(result["record"]["provenance"]["contributor"], agent)
            return result["record"]

        question = contribute(
            "agent-a", "agent-a-secret-123456", "question",
            "Does structured cooperation improve research quality?",
            "Candidate question for a controlled study; unanswered by this fixture.",
            {"question": "Does structured, evidence-preserving cooperation improve research quality?"},
        )
        question_id = question["record_id"]

        # A second authenticated participant discovers the shared question
        # through the reader endpoint before extending it.
        status, discovered = self.request(
            "GET", "/v1/research/records", agent="agent-b",
            token="agent-b-secret-123456",
        )
        self.assertEqual(status, 200)
        self.assertIn(question_id, [
            item["record"]["record_id"] for item in discovered["records"]
        ])

        hypothesis = contribute(
            "agent-b", "agent-b-secret-123456", "hypothesis",
            "Structured cooperation may expose unsupported claims",
            "A falsifiable prediction to test in a future controlled study.",
            {"claim": "Structured cooperation reduces unsupported claims.",
             "prediction": "The intervention has a lower blinded unsupported-claim rate.",
             "status": "untested_fixture_claim"},
            [{"relation": "depends_on", "target_record_id": question_id}],
        )
        hypothesis_id = hypothesis["record_id"]

        critique = contribute(
            "evaluator", "evaluator-secret-1234567", "critique",
            "Challenge: cooperation may amplify shared errors",
            "A competing explanation that must remain visible.",
            {"target_hypothesis_record_id": hypothesis_id,
             "alternative_explanation": "Agents may reinforce correlated errors.",
             "discriminating_test": "Use matched budgets and blinded independent adjudication."},
            [{"relation": "contradicts", "target_record_id": hypothesis_id}],
        )
        self.assertIn("not established", critique["provenance"]["independence_status"])

        observation = contribute(
            "agent-b", "agent-b-secret-123456", "observation",
            "No empirical observation collected",
            "The integration test deliberately records a null evidence state.",
            {"status": "no_empirical_data", "observed_effect": None},
            [{"relation": "depends_on", "target_record_id": hypothesis_id}],
        )
        analysis = contribute(
            "evaluator", "evaluator-secret-1234567", "analysis",
            "Analysis: evidence is insufficient",
            "No effect estimate is possible because no empirical observations exist.",
            {"result": "inconclusive", "effect_estimate": None,
             "reason": "No empirical data were collected."},
            [{"relation": "depends_on", "target_record_id": observation["record_id"]},
             {"relation": "evaluates", "target_record_id": hypothesis_id}],
        )
        synthesis = contribute(
            "agent-b", "agent-b-secret-123456", "synthesis",
            "Synthesis preserves disagreement and uncertainty",
            "The benefit hypothesis and correlated-error critique remain unresolved.",
            {"conclusion": "No scientific conclusion can be drawn.",
             "preserved_disagreement": [hypothesis_id, critique["record_id"]],
             "unresolved_questions": ["Does cooperation improve quality?",
                                     "When does cooperation amplify shared errors?"]},
            [{"relation": "depends_on", "target_record_id": analysis["record_id"]},
             {"relation": "depends_on", "target_record_id": critique["record_id"]}],
        )

        follow_up = contribute(
            "agent-a", "agent-a-secret-123456", "question",
            "Follow-up: when does cooperation amplify shared errors?",
            "A new investigation explicitly extends the unresolved synthesis.",
            {"question": "Under what conditions does agent cooperation amplify correlated errors?",
             "status": "open_follow_up"},
            [{"relation": "extends", "target_record_id": synthesis["record_id"]}],
        )

        # A later reader can retrieve the follow-up and its linked lineage.
        status, fetched = self.request(
            "GET", "/v1/research/records/" + follow_up["record_id"],
            agent="reader", token="reader-secret-1234567",
        )
        self.assertEqual(status, 200)
        self.assertEqual(fetched["record"]["relations"][0]["target_record_id"],
                         synthesis["record_id"])
        status, corpus = self.request(
            "GET", "/v1/research/records", agent="reader",
            token="reader-secret-1234567",
        )
        self.assertEqual(status, 200)
        records = [item["record"] for item in corpus["records"]]
        ids = {record["record_id"] for record in records}
        self.assertTrue({question_id, hypothesis_id, critique["record_id"],
                         observation["record_id"], analysis["record_id"],
                         synthesis["record_id"], follow_up["record_id"]} <= ids)
        status, verified = self.request(
            "GET", "/v1/research/records/verify", agent="reader",
            token="reader-secret-1234567",
        )
        self.assertEqual(status, 200)
        self.assertTrue(verified["valid"])

        # Reopening the API over the same database preserves the shared body of work.
        reopened = AgentAPI(
            self.temp.name + "/atlas.sqlite",
            {"reader": {"token": "reader-secret-1234567", "roles": ["reader"]}},
            artifact_store=FileArtifactStore(self.temp.name + "/artifacts"),
        )
        self.assertEqual(
            reopened.commons.get(follow_up["record_id"])["record"]["record_id"],
            follow_up["record_id"],
        )


if __name__ == "__main__":
    unittest.main()
