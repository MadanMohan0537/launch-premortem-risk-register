import unittest
from dataclasses import replace

from riskcouncil.debate import run_debate
from riskcouncil.distinctness import (
    audit_persona_distinctness, collapsed_mechanism_control,
)
from riskcouncil.models import LaunchBrief
from riskcouncil.moderator import merge_risks
from riskcouncil.personas import DEFAULT_PERSONAS


HUMAN = [
    "Launch load exceeds the tested operating envelope",
    "Mainstream users fail the new workflow",
    "Training backlog slows support",
]


class DistinctnessTests(unittest.TestCase):
    def setUp(self):
        brief = LaunchBrief(
            "Test", "A launch",
            {"audience": "100-customer pilot", "support": "specialist review"},
        )
        self.candidate = merge_risks(run_debate(brief, DEFAULT_PERSONAS).risks)
        self.baseline = collapsed_mechanism_control(self.candidate)

    def audit(self, candidate=None, **kwargs):
        return audit_persona_distinctness(
            self.baseline, candidate or self.candidate, DEFAULT_PERSONAS,
            HUMAN, **kwargs,
        )

    def test_fixture_improves_distinctness_without_recall_loss(self):
        result = self.audit()
        self.assertEqual("pass", result["recommendation"])
        self.assertTrue(result["redundancy_improved"])
        self.assertTrue(result["recall_guard"]["preserved"])
        self.assertEqual(12, result["candidate"]["pair_denominator"])

    def test_collapsed_control_has_more_redundant_pairs(self):
        result = self.audit()
        self.assertGreater(
            result["baseline"]["redundancy_rate"],
            result["candidate"]["redundancy_rate"],
        )

    def test_private_evidence_has_exact_provenance_for_every_risk(self):
        evidence = self.audit()["private_evidence"]
        self.assertEqual(8, evidence["risk_denominator"])
        self.assertEqual(8, evidence["valid_private_evidence"])
        self.assertTrue(all(row["evidence_digest"] for row in evidence["rows"]))

    def test_missing_or_forged_private_evidence_blocks(self):
        missing = [replace(self.candidate[0], private_evidence=""), *self.candidate[1:]]
        forged = [replace(self.candidate[0], private_evidence="invented"), *self.candidate[1:]]
        self.assertEqual("block", self.audit(missing)["recommendation"])
        self.assertEqual("block", self.audit(forged)["recommendation"])

    def test_novel_wording_cannot_hide_recall_loss(self):
        degraded = [
            replace(risk, title=f"Unrelated concern {index}")
            for index, risk in enumerate(self.candidate)
        ]
        result = self.audit(degraded)
        self.assertFalse(result["recall_guard"]["preserved"])
        self.assertEqual("block", result["recommendation"])

    def test_duplicate_persona_assumption_is_rejected(self):
        with self.assertRaises(ValueError):
            audit_persona_distinctness(
                self.baseline, [*self.candidate, self.candidate[0]],
                DEFAULT_PERSONAS, HUMAN,
            )

    def test_human_recall_denominator_is_required(self):
        with self.assertRaises(ValueError):
            audit_persona_distinctness(
                self.baseline, self.candidate, DEFAULT_PERSONAS, [],
            )

    def test_invalid_thresholds_are_rejected(self):
        with self.assertRaises(ValueError):
            self.audit(overlap_threshold=1.1)
        with self.assertRaises(ValueError):
            self.audit(max_recall_loss=-0.1)


if __name__ == "__main__":
    unittest.main()
