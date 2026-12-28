import http.client
import json
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer

from atlas_research_core.agent_platform import AgentAPI


class SharedResearchAPItests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        tokens = {
            "agent-a": {"token": "agent-a-secret-123456", "roles": ["coordinator", "reader"]},
            "agent-b": {"token": "agent-b-secret-123456", "roles": ["worker", "reader"]},
            "reader": {"token": "reader-secret-1234567", "roles": ["reader"]},
            "evaluator": {"token": "evaluator-secret-1234567", "roles": ["evaluator", "reader"]},
        }
        api = AgentAPI(self.temp.name + "/atlas.sqlite", tokens)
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

    def test_reader_cannot_contribute(self):
        status, _ = self.request("POST", "/v1/research/records", {
            "record_type": "question", "title": "No", "summary": "No",
            "content": {}, "limitations": ["No"],
        }, agent="reader", token="reader-secret-1234567")
        self.assertEqual(status, 403)


if __name__ == "__main__":
    unittest.main()
