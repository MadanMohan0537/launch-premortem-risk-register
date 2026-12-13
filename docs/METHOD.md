# Method and limitations

RiskCouncil uses fixed propose, rebut, and concede rounds. Each persona receives the same structured brief plus distinct private context. The moderator validates mechanisms, ownership, mitigations, score ranges, and removes near-duplicate titles only within the same assumption.

The shipped implementation is deterministic so experiments are reproducible and require no paid model. It demonstrates orchestration and evaluation mechanics, not the creative range of an LLM panel.

The P1 intervention changes only the audience assumption from a 100-customer pilot to a global 10,000-customer launch. Success is defined before execution: all four audience-linked mechanisms change, while all four support-model controls remain stable. This is a structural test; blind human ratings are planned and not claimed.

P2 creates one falsification card per validated risk. A card must name the
test, metric direction, threshold, minimum sample, exact evidence scope, power
limitation, and decision deadline. Evidence can produce keep,
retire_candidate, or insufficient_evidence. A threshold pass with too little
data or the wrong scope is insufficient; the software never automatically
deletes or declares a risk false.

The frozen experiment resolves four of eight cards in four authored review
hours, versus zero mechanically resolved risks in a plain register. That
demonstrates workflow arithmetic only. It is not evidence that the tests are
cheap, adequately powered, or useful in a real launch.

The persona-distinctness audit groups risks by assumption and enumerates every
cross-persona pair. It compares lexical mechanism similarity with a frozen
collapsed-mechanism control, verifies that each risk carries the exact private
context and registered source for its persona, and applies a recall floor based
on the same frozen human list. The gate passes only when redundancy strictly
improves, provenance coverage is complete, and recall is preserved. SHA-256
digests make the attached evidence auditable without duplicating private context
in the report. This is a contract test for the pipeline, not a causal test of
persona reasoning.

The evidence citation ledger registers exact spans from the brief summary and
named assumptions, including character offsets and SHA-256 digests. For each
validated risk, it separates the parenthesized assumption premise from the
generated causal mechanism. Exact premise text is linked to its source span;
mechanism text not present in the supplied brief is placed in an unsupported
review queue. Unsupported means absent from the supplied brief, not false. A
frozen injected regulator-ban claim checks that the queue detects a known
unsupported claim and reports the 1/1 denominator. Review load is an authored
three-minute estimate per unsupported mechanism, not observed reviewer effort.

The facilitation budget evaluates propose, rebut, and concede in declared order.
A risk counts as novel actionable yield only when its ID first appears and its
register row passes validation. The first eligible stop must occur after at
least two rounds, fall below a frozen 0.25 risks-per-note threshold, and match
the complete fixed-round register's recall against the same human list. The
fixture stops after rebuttal and saves eight notes, estimated as four minutes at
an authored 0.5 minute per note. A late customer warning fixture verifies that
recall loss blocks the stop. This does not measure real reviewer time or prove
that concession has no value.

Important limitations:

- Generated risks are hypotheses, not forecasts, legal advice, or substitutes for affected experts.
- Token overlap is not a semantic gold standard and can misclassify paraphrases.
- Persona templates reflect their author's framing and can omit stakeholders.
- Synthetic briefs cannot establish real-world recall or reviewer value.
- Likelihood and impact scores are ordinal prompts for discussion, not calibrated probabilities.
- Human-baseline comparison is sensitive to wording and the completeness of the human list.
- Falsification thresholds, review hours, and sample sizes are synthetic inputs, not measured operating results.
- A retirement candidate means only that declared evidence passed its declared test; hidden mechanisms and weak test power can remain.
- Lexical distinctness can miss paraphrases and overvalue unusual wording; the collapsed control is deliberately weak.
- Exact evidence provenance proves attachment, not causal use. A counterfactual evidence-use test remains planned.
- The recall guard inherits omissions and wording sensitivity from its small authored human list.
- Exact citation matching misses paraphrases and does not verify that a cited source is true or causally relevant.
- Unsupported labels identify missing brief evidence only; they are not fact-checking or falsity judgments.
- The seeded 1/1 detection result verifies a deterministic workflow path, not general unsupported-claim recall.
- Marginal yield counts new validated register rows, not insight quality inside rebuttals or concessions.
- Facilitation savings use authored note-review time; no participant timing study has been run.
- The stopping recall floor can preserve a benchmark while missing concerns absent from its small human list.

