import unittest
from dataclasses import replace

from riskcouncil.citations import (
    brief_source_spans, build_citation_ledger, citation_detection_experiment,
)
from riskcouncil.debate import run_debate
from riskcouncil.models import LaunchBrief
from riskcouncil.moderator import merge_risks
from riskcouncil.personas import DEFAULT_PERSONAS


class CitationLedgerTests(unittest.TestCase):
    def setUp(self):
        self.brief = LaunchBrief(
            "Test", "A controlled launch with specialist review.",
            {"audience": "100-customer pilot", "support": "specialist review"},
        )
        self.risks = merge_risks(run_debate(self.brief, DEFAULT_PERSONAS).risks)

    def test_exact_brief_spans_have_offsets_and_digests(self):
        spans = brief_source_spans(self.brief)
        self.assertEqual(3, len(spans))
        self.assertTrue(all(span.start == 0 and span.end == len(span.text) for span in spans))
        ledger = build_citation_ledger(self.brief, self.risks)
        self.assertTrue(all(len(span["digest"]) == 64 for span in ledger["source_spans"]))

    def test_every_risk_premise_is_cited_and_mechanisms_are_queued(self):
        ledger = build_citation_ledger(self.brief, self.risks)
        self.assertEqual(8, ledger["risk_denominator"])
        self.assertEqual(16, ledger["claim_denominator"])
        self.assertEqual(8, ledger["risks_with_cited_premise"])
        self.assertEqual(8, ledger["unsupported_claims"])
        self.assertEqual(24.0, ledger["estimated_review_minutes"])

    def test_seeded_unsupported_claim_is_detected(self):
        result = citation_detection_experiment(self.brief, self.risks)
        self.assertEqual(1, result["seeded_unsupported_claims"])
        self.assertEqual(1, result["detected_seeded_claims"])
        self.assertEqual(1, result["detection_recall"])

    def test_unsupported_does_not_mean_false(self):
        ledger = build_citation_ledger(self.brief, self.risks)
        self.assertIn(
            "Unsupported means absent from the supplied brief, not false.",
            ledger["limitations"],
        )

    def test_missing_assumption_marker_queues_full_mechanism(self):
        changed = [replace(self.risks[0], mechanism="A novel uncited mechanism."), *self.risks[1:]]
        ledger = build_citation_ledger(self.brief, changed)
        row = next(claim for claim in ledger["claims"] if claim["risk_id"] == changed[0].risk_id)
        self.assertEqual("unsupported", row["status"])

    def test_invalid_contracts_fail_closed(self):
        with self.assertRaises(ValueError):
            build_citation_ledger(self.brief, [])
        with self.assertRaises(ValueError):
            build_citation_ledger(self.brief, self.risks, review_minutes_per_unsupported_claim=-1)
        unknown = [replace(self.risks[0], assumption="missing"), *self.risks[1:]]
        with self.assertRaises(ValueError):
            build_citation_ledger(self.brief, unknown)


if __name__ == "__main__":
    unittest.main()
