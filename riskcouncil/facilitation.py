"""Round-level facilitation budgets with a documented-cause recall guard."""

from __future__ import annotations

from .compare import compare_human
from .models import DebateNote, Risk
from .moderator import validate_register


def evaluate_facilitation_budget(
    notes: list[DebateNote],
    risks: list[Risk],
    human_titles: list[str],
    *,
    round_order: tuple[str, ...] = ("propose", "rebut", "concede"),
    minimum_rounds: int = 2,
    marginal_yield_threshold: float = 0.25,
    minutes_per_note: float = 0.5,
) -> dict:
    """Recommend a bounded stop without sacrificing frozen-list recall.

    A risk becomes available in the first round that references it. Novel,
    actionable yield counts previously unseen risk IDs whose register rows pass
    validation. The recall guard compares every candidate stop with the complete
    fixed-round register; it is deliberately a fixture guard, not a quality
    claim about risks missing from the human list.
    """
    if not round_order or len(set(round_order)) != len(round_order):
        raise ValueError("round_order must contain unique round names")
    if not 1 <= minimum_rounds <= len(round_order):
        raise ValueError("minimum_rounds must fit within round_order")
    if not 0 <= marginal_yield_threshold <= 1:
        raise ValueError("marginal_yield_threshold must be between zero and one")
    if minutes_per_note <= 0:
        raise ValueError("minutes_per_note must be positive")
    unknown = sorted({note.round for note in notes} - set(round_order))
    if unknown:
        raise ValueError(f"notes contain unknown rounds: {unknown}")

    risk_by_id = {risk.risk_id: risk for risk in risks}
    if len(risk_by_id) != len(risks):
        raise ValueError("risk IDs must be unique")
    referenced = {note.risk_id for note in notes}
    if referenced - set(risk_by_id):
        raise ValueError("every note must reference a registered risk")

    full_comparison = compare_human(risks, human_titles)
    recall_floor = full_comparison["human_recall"]
    seen: set[str] = set()
    cumulative: list[Risk] = []
    rounds: list[dict] = []
    stop_after: str | None = None

    for index, round_name in enumerate(round_order, start=1):
        round_notes = [note for note in notes if note.round == round_name]
        new_ids = []
        for note in round_notes:
            if note.risk_id not in seen:
                seen.add(note.risk_id)
                new_ids.append(note.risk_id)
        new_risks = [risk_by_id[risk_id] for risk_id in new_ids]
        actionable = [risk for risk in new_risks if not validate_register([risk])]
        cumulative.extend(actionable)
        comparison = compare_human(cumulative, human_titles)
        recall = comparison["human_recall"]
        recall_preserved = recall == recall_floor
        denominator = len(round_notes)
        marginal_yield = len(actionable) / denominator if denominator else 0.0
        row = {
            "round": round_name,
            "notes": denominator,
            "new_risks": len(new_risks),
            "novel_actionable_risks": len(actionable),
            "marginal_yield": marginal_yield,
            "cumulative_risks": len(cumulative),
            "human_recall": recall,
            "recall_preserved": recall_preserved,
        }
        rounds.append(row)
        if (stop_after is None and index < len(round_order)
                and index >= minimum_rounds and recall_preserved
                and marginal_yield < marginal_yield_threshold):
            stop_after = round_name

    selected_rounds = (round_order.index(stop_after) + 1
                       if stop_after is not None else len(round_order))
    selected_names = set(round_order[:selected_rounds])
    selected_notes = sum(note.round in selected_names for note in notes)
    fixed_notes = len(notes)
    fixed_minutes = fixed_notes * minutes_per_note
    budgeted_minutes = selected_notes * minutes_per_note
    return {
        "recommendation": "stop" if stop_after else "complete_fixed_rounds",
        "stop_after_round": stop_after,
        "rounds_completed": selected_rounds,
        "fixed_rounds": len(round_order),
        "rounds": rounds,
        "recall_floor": recall_floor,
        "recall_guard_preserved": bool(
            stop_after and rounds[selected_rounds - 1]["recall_preserved"]
        ),
        "marginal_yield_threshold": marginal_yield_threshold,
        "fixed_notes": fixed_notes,
        "budgeted_notes": selected_notes,
        "fixed_review_minutes": fixed_minutes,
        "budgeted_review_minutes": budgeted_minutes,
        "review_minutes_saved": fixed_minutes - budgeted_minutes,
        "minutes_per_note": minutes_per_note,
    }
