from dataclasses import replace
import unittest

from riskcouncil.debate import run_debate
from riskcouncil.facilitation import evaluate_facilitation_budget
from riskcouncil.models import DebateNote, LaunchBrief
from riskcouncil.personas import DEFAULT_PERSONAS


HUMAN = [
    "Launch load exceeds the tested operating envelope",
    "Mainstream users fail the new workflow",
    "Training backlog slows support",
]


class FacilitationBudgetTests(unittest.TestCase):
    def setUp(self):
        brief = LaunchBrief(
            "Atlas", "Launch support workflow", {
                "audience": "small pilot of 100 customers",
                "support_model": "specialist review for every exception",
            },
        )
        self.debate = run_debate(brief, DEFAULT_PERSONAS)

    def test_fixture_stops_after_rebut_with_recall_guard(self):
        report = evaluate_facilitation_budget(
            self.debate.notes, self.debate.risks, HUMAN,
        )
        self.assertEqual("stop", report["recommendation"])
        self.assertEqual("rebut", report["stop_after_round"])
        self.assertTrue(report["recall_guard_preserved"])
        self.assertEqual(4.0, report["review_minutes_saved"])

    def test_round_denominators_and_yield_are_explicit(self):
        report = evaluate_facilitation_budget(
            self.debate.notes, self.debate.risks, HUMAN,
        )
        self.assertEqual([8, 8, 8], [row["notes"] for row in report["rounds"]])
        self.assertEqual([8, 0, 0], [row["novel_actionable_risks"] for row in report["rounds"]])
        self.assertEqual(1.0, report["rounds"][0]["marginal_yield"])

    def test_recall_loss_blocks_early_stop(self):
        risks = self.debate.risks
        late_ids = {risk.risk_id for risk in risks if risk.persona == "customer"}
        notes = [note for note in self.debate.notes
                 if not (note.round == "propose" and note.risk_id in late_ids)]
        notes.extend(DebateNote("concede", risk.persona, risk.risk_id,
                                "late minority warning")
                     for risk in risks if risk.risk_id in late_ids)
        report = evaluate_facilitation_budget(notes, risks, HUMAN)
        self.assertEqual("complete_fixed_rounds", report["recommendation"])
        self.assertIsNone(report["stop_after_round"])

    def test_invalid_register_row_is_not_actionable_yield(self):
        risks = list(self.debate.risks)
        risks[0] = replace(risks[0], mechanism="too vague")
        report = evaluate_facilitation_budget(self.debate.notes, risks, HUMAN)
        self.assertEqual(7, report["rounds"][0]["novel_actionable_risks"])

    def test_unknown_round_and_risk_fail_closed(self):
        with self.assertRaisesRegex(ValueError, "unknown rounds"):
            evaluate_facilitation_budget(
                self.debate.notes + [DebateNote("free_chat", "x", self.debate.risks[0].risk_id, "x")],
                self.debate.risks, HUMAN,
            )
        with self.assertRaisesRegex(ValueError, "registered risk"):
            evaluate_facilitation_budget(
                self.debate.notes + [DebateNote("rebut", "x", "missing", "x")],
                self.debate.risks, HUMAN,
            )

    def test_budget_parameters_validate(self):
        for kwargs in ({"minimum_rounds": 0}, {"marginal_yield_threshold": 1.1},
                       {"minutes_per_note": 0}):
            with self.assertRaises(ValueError):
                evaluate_facilitation_budget(
                    self.debate.notes, self.debate.risks, HUMAN, **kwargs,
                )


if __name__ == "__main__":
    unittest.main()
