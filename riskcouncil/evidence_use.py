"""Controlled removal of one persona's context, separate from citation checks."""

from dataclasses import replace

from .compare import compare_human
from .debate import run_debate
from .moderator import merge_risks


def _register(brief, personas):
    return merge_risks(run_debate(brief, personas).risks)


def audit_evidence_use(brief, personas, target, human_titles, *, build_register=_register):
    """Check mechanism sensitivity with stable IDs and a frozen human list."""
    personas = tuple(personas)
    matches = [p for p in personas if p.name == target]
    if len(matches) != 1 or not matches[0].private_context.strip() or not human_titles:
        raise ValueError("require one target with context and a nonempty human reference list")
    before = build_register(brief, personas)
    after = build_register(brief, tuple(
        replace(p, private_context="") if p.name == target else p for p in personas))
    old, new = ({r.risk_id: r for r in rows} for rows in (before, after))
    aligned = len(old) == len(before) and len(new) == len(after) and old.keys() == new.keys()
    aligned = aligned and all(
        (r.persona, r.assumption) == (new[key].persona, new[key].assumption)
        for key, r in old.items())
    targets = sorted(key for key, r in old.items() if r.persona == target)
    controls = sorted(set(old) - set(targets))
    changed = sorted(key for key in old.keys() & new.keys()
                     if old[key].mechanism != new[key].mechanism)
    changed_set = set(changed)
    before_matches = compare_human(before, human_titles)["human_risks_matched"]
    after_matches = compare_human(after, human_titles)["human_risks_matched"]
    return {
        "persona": target, "paired_register": aligned,
        "target_count": len(targets), "control_count": len(controls),
        "changed_targets": [key for key in targets if key in changed_set],
        "changed_controls": [key for key in controls if key in changed_set],
        "human_reference_count": len(human_titles),
        "human_matches_before": before_matches, "human_matches_after": after_matches,
        "accepted": (aligned and bool(targets and controls)
                     and changed_set == set(targets) and after_matches >= before_matches),
    }
