"""Exact-source citation ledger for generated risk mechanisms."""

from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from hashlib import sha256
import re

from .models import LaunchBrief, Risk


@dataclass(frozen=True)
class SourceSpan:
    span_id: str
    field: str
    text: str
    start: int
    end: int

    def to_dict(self) -> dict:
        result = asdict(self)
        result["digest"] = sha256(self.text.encode()).hexdigest()
        return result


def brief_source_spans(brief: LaunchBrief) -> list[SourceSpan]:
    spans = [SourceSpan("brief:summary", "summary", brief.summary, 0, len(brief.summary))]
    for key, value in sorted(brief.assumptions.items()):
        spans.append(SourceSpan(
            f"brief:assumption:{key}", f"assumptions.{key}", value, 0, len(value)
        ))
    return spans


def _claim_id(risk_id: str, kind: str, text: str) -> str:
    return sha256(f"{risk_id}|{kind}|{text}".encode()).hexdigest()[:16]


def _sentences(text: str) -> list[str]:
    return [item.strip() for item in re.split(r"(?<=[.!?])\s+", text.strip()) if item.strip()]


def build_citation_ledger(
    brief: LaunchBrief,
    risks: list[Risk],
    *,
    review_minutes_per_unsupported_claim: float = 3.0,
) -> dict:
    """Cite exact premise values and queue generated mechanism claims."""
    if not risks:
        raise ValueError("risks must not be empty")
    if review_minutes_per_unsupported_claim < 0:
        raise ValueError("review minutes must be non-negative")
    ids = [risk.risk_id for risk in risks]
    if len(ids) != len(set(ids)):
        raise ValueError("risk ids must be unique")

    spans = brief_source_spans(brief)
    span_by_id = {span.span_id: span for span in spans}
    claims = []
    for risk in sorted(risks, key=lambda item: item.risk_id):
        if risk.assumption not in brief.assumptions:
            raise ValueError(f"{risk.risk_id}: unknown assumption {risk.assumption}")
        value = brief.assumptions[risk.assumption]
        marker = f"({value})"
        marker_at = risk.mechanism.find(marker)
        if marker_at >= 0:
            span_id = f"brief:assumption:{risk.assumption}"
            claims.append({
                "claim_id": _claim_id(risk.risk_id, "premise", value),
                "risk_id": risk.risk_id,
                "kind": "premise",
                "text": value,
                "status": "cited",
                "source_span_ids": [span_id],
                "source_text_matches": [span_by_id[span_id].text],
            })
            remainder = risk.mechanism[marker_at + len(marker):].strip()
        else:
            remainder = risk.mechanism.strip()

        for sentence in _sentences(remainder):
            exact = [span.span_id for span in spans if sentence in span.text]
            claims.append({
                "claim_id": _claim_id(risk.risk_id, "mechanism", sentence),
                "risk_id": risk.risk_id,
                "kind": "mechanism",
                "text": sentence,
                "status": "cited" if exact else "unsupported",
                "source_span_ids": exact,
                "source_text_matches": [span_by_id[item].text for item in exact],
            })

    unsupported = [claim for claim in claims if claim["status"] == "unsupported"]
    cited = len(claims) - len(unsupported)
    risks_with_cited_premise = {
        claim["risk_id"] for claim in claims
        if claim["kind"] == "premise" and claim["status"] == "cited"
    }
    return {
        "source_spans": [span.to_dict() for span in spans],
        "risk_denominator": len(risks),
        "claim_denominator": len(claims),
        "cited_claims": cited,
        "unsupported_claims": len(unsupported),
        "unsupported_rate": round(len(unsupported) / len(claims), 6),
        "risks_with_cited_premise": len(risks_with_cited_premise),
        "premise_coverage": round(len(risks_with_cited_premise) / len(risks), 6),
        "estimated_review_minutes": round(
            len(unsupported) * review_minutes_per_unsupported_claim, 6
        ),
        "review_minutes_per_unsupported_claim": review_minutes_per_unsupported_claim,
        "claims": claims,
        "limitations": [
            "Unsupported means absent from the supplied brief, not false.",
            "Exact matching does not resolve paraphrases or source truthfulness.",
            "Review-minute estimates are authored assumptions, not observations.",
        ],
    }


def citation_detection_experiment(brief: LaunchBrief, risks: list[Risk]) -> dict:
    """Seed one known unsupported claim and report its exact denominator."""
    seed = "The regulator has already prohibited this launch worldwide."
    if any(seed in span.text for span in brief_source_spans(brief)):
        raise ValueError("seeded claim must not already exist in the brief")
    mutated = [replace(risks[0], mechanism=f"{risks[0].mechanism} {seed}"), *risks[1:]]
    ledger = build_citation_ledger(brief, mutated)
    detected = [
        claim for claim in ledger["claims"]
        if claim["text"] == seed and claim["status"] == "unsupported"
    ]
    return {
        "seeded_unsupported_claims": 1,
        "detected_seeded_claims": len(detected),
        "detection_recall": len(detected),
        "seed_text": seed,
        "claim_denominator": ledger["claim_denominator"],
        "unsupported_claims": ledger["unsupported_claims"],
    }
