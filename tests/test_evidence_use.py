from dataclasses import replace
import unittest

from riskcouncil.demo import run_demo
from riskcouncil.evidence_use import audit_evidence_use, _register
from riskcouncil.models import LaunchBrief
from riskcouncil.personas import DEFAULT_PERSONAS


class EvidenceUseTests(unittest.TestCase):
    def test_shipped_templates_fail_despite_attached_context(self):
        audit = run_demo()["evidence_use_counterfactual"]
        self.assertTrue(audit["paired_register"])
        self.assertEqual((audit["target_count"], audit["control_count"]), (2, 6))
        self.assertEqual(audit["changed_targets"], [])
        self.assertFalse(audit["accepted"])

    def test_context_sensitive_control_and_unrelated_change(self):
        brief = LaunchBrief("Fixture", "Synthetic", {"audience": "small pilot"})
        human = ["Launch load exceeds the tested operating envelope"]
        for spillover in (False, True):
            def build(brief, personas):
                context = personas[0].private_context
                return [replace(r, mechanism=r.mechanism + context)
                        if r.persona == "engineering" or spillover else r
                        for r in _register(brief, personas)]

            report = audit_evidence_use(brief, DEFAULT_PERSONAS, "engineering",
                                        human, build_register=build)
            self.assertEqual(len(report["changed_targets"]), 1)
            self.assertEqual(report["accepted"], not spillover)
