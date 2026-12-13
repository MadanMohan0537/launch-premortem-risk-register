from __future__ import annotations

from .models import LaunchBrief, Risk
from .falsification import FalsificationCard


def markdown_report(
    brief: LaunchBrief, risks: list[Risk], comparison: dict, intervention: dict,
    cards: list[FalsificationCard] | None = None,
    falsification: dict | None = None,
    distinctness: dict | None = None,
    citations: dict | None = None,
    facilitation: dict | None = None,
) -> str:
    lines = [f"# {brief.name} premortem", "", brief.summary, "", "## Risk register", "", "| Score | Risk | Mechanism | Owner | Mitigation |", "|---:|---|---|---|---|"]
    for risk in sorted(risks, key=lambda r: (-r.score, r.title)):
        lines.append(f"| {risk.score} | {risk.title} | {risk.mechanism} | {risk.owner} | {risk.mitigation} |")
    if cards:
        lines += ["", "## Falsification cards", "", "| Risk | Test | Threshold | Scope | Deadline |", "|---|---|---|---|---|"]
        by_id = {risk.risk_id: risk for risk in risks}
        for card in cards:
            lines.append(
                f"| {by_id[card.risk_id].title} | {card.test} | "
                f"{card.metric} {card.operator} {card.threshold} "
                f"(n≥{card.minimum_sample}) | {card.scope} | "
                f"{card.decision_deadline} |"
            )
    lines += ["", "## Evaluation", "", f"- Human-list recall: {comparison['human_recall']}", f"- Risks novel to human list: {comparison['agent_risks_novel_to_human_list']}", f"- Assumption intervention targeted: {intervention['targeted']}"]
    if falsification:
        lines += [
            f"- Falsification retire candidates: {falsification['retire_candidates']}/{falsification['cards']}",
            f"- Resolved per review hour: {falsification['resolved_per_review_hour']}",
        ]
    if distinctness:
        candidate = distinctness["candidate"]
        lines += [
            f"- Persona distinctness audit: {distinctness['recommendation']}",
            f"- Cross-persona redundant pairs: {candidate['redundant_pairs']}/{candidate['pair_denominator']}",
            f"- Private-evidence provenance coverage: {distinctness['private_evidence']['coverage']}",
            f"- Human-list recall preserved: {distinctness['recall_guard']['preserved']}",
        ]
    if citations:
        lines += [
            f"- Premise citation coverage: {citations['risks_with_cited_premise']}/{citations['risk_denominator']}",
            f"- Unsupported mechanism claims queued: {citations['unsupported_claims']}/{citations['claim_denominator']}",
            f"- Estimated citation-review minutes: {citations['estimated_review_minutes']}",
        ]
    if facilitation:
        lines += [
            f"- Facilitation budget: {facilitation['recommendation']} after {facilitation['stop_after_round']}",
            f"- Recall guard preserved: {facilitation['recall_guard_preserved']}",
            f"- Estimated review minutes saved: {facilitation['review_minutes_saved']}",
        ]
    lines += ["", "> Generated risks are hypotheses for review, not predictions or professional advice."]
    return "\n".join(lines) + "\n"

