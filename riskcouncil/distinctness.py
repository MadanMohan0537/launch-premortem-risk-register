"""Auditable lexical persona-distinctness checks with recall protection."""

from __future__ import annotations

from dataclasses import replace
from hashlib import sha256
from itertools import combinations
import math

from .compare import compare_human
from .models import Persona, Risk
from .moderator import similarity


def collapsed_mechanism_control(risks: list[Risk]) -> list[Risk]:
    """Frozen bad control: every persona repeats one generic mechanism."""
    generic = (
        "The declared launch assumption creates operational uncertainty that "
        "could cause failure without additional review and mitigation."
    )
    return [replace(risk, mechanism=generic) for risk in risks]


def _validate_register_shape(risks: list[Risk], label: str) -> None:
    if not risks:
        raise ValueError(f"{label} risks must not be empty")
    keys = [(risk.persona, risk.assumption) for risk in risks]
    if len(keys) != len(set(keys)):
        raise ValueError(f"{label} has duplicate persona-assumption rows")


def _overlap(risks: list[Risk], threshold: float) -> dict:
    by_assumption: dict[str, list[Risk]] = {}
    for risk in risks:
        by_assumption.setdefault(risk.assumption, []).append(risk)
    rows = []
    for assumption in sorted(by_assumption):
        for left, right in combinations(
            sorted(by_assumption[assumption], key=lambda item: item.persona), 2
        ):
            if left.persona == right.persona:
                continue
            score = similarity(left.mechanism, right.mechanism)
            rows.append({
                "assumption": assumption,
                "personas": [left.persona, right.persona],
                "similarity": round(score, 6),
                "redundant": score >= threshold,
            })
    redundant = sum(row["redundant"] for row in rows)
    return {
        "pair_denominator": len(rows),
        "redundant_pairs": redundant,
        "redundancy_rate": round(redundant / len(rows), 6) if rows else 0.0,
        "mean_similarity": round(
            sum(row["similarity"] for row in rows) / len(rows), 6
        ) if rows else 0.0,
        "max_similarity": max((row["similarity"] for row in rows), default=0.0),
        "pairs": rows,
    }


def _provenance(risks: list[Risk], personas: tuple[Persona, ...]) -> dict:
    registry = {persona.name: persona for persona in personas}
    rows = []
    for risk in sorted(risks, key=lambda item: (item.persona, item.assumption)):
        persona = registry.get(risk.persona)
        expected_source = f"persona:{risk.persona}:private_context"
        valid = bool(
            persona
            and risk.private_evidence
            and risk.private_evidence == persona.private_context
            and risk.private_evidence_source == expected_source
        )
        rows.append({
            "risk_id": risk.risk_id,
            "persona": risk.persona,
            "assumption": risk.assumption,
            "source": risk.private_evidence_source,
            "evidence_digest": sha256(risk.private_evidence.encode()).hexdigest()
            if risk.private_evidence else None,
            "valid": valid,
        })
    valid = sum(row["valid"] for row in rows)
    return {
        "risk_denominator": len(rows),
        "valid_private_evidence": valid,
        "coverage": round(valid / len(rows), 6) if rows else 0.0,
        "rows": rows,
    }


def audit_persona_distinctness(
    baseline: list[Risk],
    candidate: list[Risk],
    personas: tuple[Persona, ...],
    human_titles: list[str],
    *,
    overlap_threshold: float = 0.5,
    max_recall_loss: float = 0.0,
) -> dict:
    """Compare redundancy while preventing novelty-at-any-cost promotion."""
    _validate_register_shape(baseline, "baseline")
    _validate_register_shape(candidate, "candidate")
    if not 0.0 <= overlap_threshold <= 1.0:
        raise ValueError("overlap_threshold must be between zero and one")
    if not math.isfinite(max_recall_loss) or not 0.0 <= max_recall_loss <= 1.0:
        raise ValueError("max_recall_loss must be between zero and one")
    if not personas or len({persona.name for persona in personas}) != len(personas):
        raise ValueError("personas must be non-empty and uniquely named")
    if not human_titles:
        raise ValueError("human_titles are required for the recall guard")

    baseline_overlap = _overlap(baseline, overlap_threshold)
    candidate_overlap = _overlap(candidate, overlap_threshold)
    provenance = _provenance(candidate, personas)
    baseline_recall = compare_human(baseline, human_titles)["human_recall"]
    candidate_recall = compare_human(candidate, human_titles)["human_recall"]
    recall_floor = baseline_recall - max_recall_loss
    recall_preserved = candidate_recall >= recall_floor
    redundancy_improved = (
        candidate_overlap["redundancy_rate"]
        < baseline_overlap["redundancy_rate"]
    )
    passed = (
        redundancy_improved
        and provenance["coverage"] == 1.0
        and recall_preserved
        and candidate_overlap["pair_denominator"] > 0
    )
    return {
        "overlap_threshold": overlap_threshold,
        "baseline": baseline_overlap,
        "candidate": candidate_overlap,
        "private_evidence": provenance,
        "recall_guard": {
            "human_risk_denominator": len(human_titles),
            "baseline_recall": baseline_recall,
            "candidate_recall": candidate_recall,
            "maximum_allowed_loss": max_recall_loss,
            "floor": recall_floor,
            "preserved": recall_preserved,
        },
        "redundancy_improved": redundancy_improved,
        "recommendation": "pass" if passed else "block",
    }
