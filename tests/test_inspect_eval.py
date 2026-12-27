import unittest

from atlas_research_core.inspect_eval import parse_verdict


class InspectEvalParsingTests(unittest.TestCase):
    def test_accepts_only_the_three_atlas_verdicts(self):
        for verdict in ("supported", "contradicted", "unknown"):
            with self.subTest(verdict=verdict):
                self.assertEqual(
                    parse_verdict('{"verdict": "' + verdict + '", "explanation": "ok"}'),
                    verdict,
                )

    def test_rejects_malformed_or_non_atlas_outputs(self):
        for output in (
            None,
            "",
            "not json",
            "[]",
            '{"verdict": "maybe"}',
            '{"verdict": "supported"',
            '{"result": "supported"}',
        ):
            with self.subTest(output=output):
                self.assertIsNone(parse_verdict(output))


if __name__ == "__main__":
    unittest.main()
