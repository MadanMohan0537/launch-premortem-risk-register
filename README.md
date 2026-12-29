# RiskCouncil

[![CI](https://github.com/MadanMohan0537/launch-premortem-risk-register/actions/workflows/ci.yml/badge.svg)](https://github.com/MadanMohan0537/launch-premortem-risk-register/actions/workflows/ci.yml)

RiskCouncil turns a launch brief into a structured, multi-perspective premortem. Engineering, legal, finance, and customer personas propose risks, rebut one another, preserve concessions, and produce an auditable risk register with mechanisms, likelihood, impact, owners, and mitigations.

> **Project Lab traceability:** catalog Project 07, originally “Multi-Agent Premortem.” RiskCouncil is the product name; this metadata prevents the renamed idea from being built twice.

## What problem it solves

Premortems are often skipped, socially constrained, or reduced to generic statements such as “users may not adopt.” RiskCouncil requires every risk to name a mechanism and assumption, then measures overlap with a human list. It does not claim that synthetic personas predict the future.

## Implemented scope

The demo JSON includes an `evidence_use_counterfactual` audit: remove only
engineering's private context, pair stable risk IDs, and check mechanism
changes and frozen human-list recall. Atlas exposes a gap: 0/2 target
mechanisms change and 0/6 controls change, despite context provenance.
An audit failure is diagnostic, not a CLI failure or a launch decision.

- Four personas with distinct goals, private context, and forbidden moves.
- Fixed propose, rebut, and concede rounds for reproducible debates.
- Risk register with likelihood, impact, score, owner, mitigation, and hypothesis label.
- Validation that rejects vague mechanisms and incomplete register rows.
- Deterministic near-duplicate merging that preserves assumption provenance.
- Comparison with a human premortem: recall denominator and risks novel to the list.
- Markdown and JSON exports.
- Reproducible synthetic Atlas launch fixture.
- **P1 assumption intervention:** change one launch premise and verify linked risks change while unchanged assumptions act as controls.
- **P2 risk falsification cards:** attach a scoped disconfirming test, metric threshold, minimum sample, power note, and decision deadline to every risk; never treat weak evidence as safety.
- **Persona distinctness audit:** compare cross-persona mechanism overlap against a deliberately collapsed control, verify private-evidence provenance, and block novelty gains that reduce human-list recall.
- **Evidence citation ledger:** split premise evidence from generated mechanism claims, link exact brief spans with offsets and digests, mark uncited claims unsupported, and expose review-load denominators.
- **Facilitation budget:** measure round-level novel/actionable risk yield, require a fixed human-list recall floor before stopping, and compare estimated review minutes with the complete fixed-round baseline.

Real LLM adapters, hosted collaboration, blind reviewer collection, historical-incident benchmarks, and organizational postmortem ingestion are planned—not implemented.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
riskcouncil --markdown premortem.md --json premortem.json
```

Run tests:

```bash
python -m unittest discover -s tests -v
```

No API key, model download, network request, paid service, or confidential data is required.

## Workflow

```mermaid
flowchart TD
    A[Structured launch brief] --> B[Persona proposals]
    B --> C[Rebut and concede rounds]
    C --> D[Moderator validation and merge]
    D --> E[Risk register and human comparison]
    E --> F[Assumption intervention]
    E --> G[Falsification cards]
    G --> H[Retire, keep, or insufficient evidence]
    E --> I[Persona distinctness audit]
    E --> J[Evidence citation ledger]
    E --> K[Facilitation budget]
```

## P1 experiment

The frozen baseline assumes a 100-customer pilot with specialist review. The variant changes only the audience to a global 10,000-customer launch. The acceptance rule is set in advance:

- all four audience-linked mechanisms must change;
- all four support-model mechanisms must remain unchanged;
- denominators and every comparison row must be exported.

The fixture passes this structural check. That establishes correct intervention behavior, not causal validity. Blind human review is the next required validation.

## P2 falsification experiment

Every frozen register row receives a falsification card. Engineering risks use
failure-injection load trials, legal risks use a claim-evidence census,
finance risks use sampled exception cost, and customer risks use task-based
sessions. Every card records its evidence scope and an explicit power
limitation.

The reproducible fixture evaluates eight cards:

| Outcome | Count |
|---|---:|
| Retirement candidates | 4 |
| Risks kept | 4 |
| Insufficient evidence | 0 |
| Review hours | 4.0 |
| Retirement candidates per review hour | 1.0 |

A passing threshold is not enough: a sample below the declared minimum or
evidence from another launch scope returns insufficient evidence. Retirement
remains a human decision; RiskCouncil only produces candidates.

## Persona distinctness experiment

The audit compares the shipped eight-risk register with a deliberately collapsed
control that replaces every mechanism with the same generic sentence. For each
assumption it evaluates every cross-persona pair, so the denominator is explicit:
four personas across two assumptions produce twelve comparisons. The fixture
requires the candidate redundancy rate to be strictly lower than the control,
all eight risks to carry exact registered private-context provenance, and
human-list recall to stay at or above the control's recall.

The fixture passes those structural gates. This does not prove that the personas
reason differently: lexical overlap misses paraphrases, exact evidence attachment
does not prove the evidence caused the output, and the three-item authored human
list is not a real-world recall benchmark.

## Evidence citation experiment

The ledger separates each risk's brief premise from its generated causal
mechanism. On the frozen eight-risk register it produces 16 claim records:

| Claim status | Count | Meaning |
|---|---:|---|
| Exact brief citation | 8 | The assumption value appears in a named brief span |
| Unsupported | 8 | The generated mechanism is absent from the supplied brief and needs review |

Every source span includes a field path, character offsets, exact text, and a
SHA-256 digest. At an authored three minutes per unsupported claim, the review
estimate is 24 minutes. A seeded unsupported regulator-ban sentence is detected
1/1. “Unsupported” never means false; exact citation presence also does not
prove that the source itself is true or that the causal inference is valid.

## Facilitation-budget experiment

The frozen debate contains eight notes in each of three rounds. Proposal yields
eight validated risks; rebuttal adds no new register rows but preserves the
complete fixture's 2/3 documented-cause recall. With a predeclared 0.25 marginal
yield floor, at least two completed rounds, and 0.5 authored review minutes per
note, the evaluator recommends stopping after rebuttal: 16 rather than 24 notes,
or 8 rather than 12 estimated minutes. A seeded customer warning introduced
only during concession blocks the early stop because the recall floor has not
yet been reached.

These are workflow arithmetic results on an authored fixture. The small human
list is incomplete, note time is not observed, and zero new rows does not mean a
round has no deliberative value.

## Demo output

The baseline generates eight validated register rows and twenty-four debate notes. Against a three-item synthetic human list, it reports the matched count, recall, and agent risks absent from that list. These numbers are demonstrations over authored fixtures, not evidence of superior facilitation.

## Design choices

- Fixed rounds make runs comparable and prevent unbounded agent chatter.
- Assumptions are structured inputs, making intervention possible.
- Mechanisms are mandatory because generic risk labels are not actionable.
- Likelihood and impact remain visible ordinal judgments, not false probabilities.
- The deterministic engine makes tests free and repeatable; model adapters can be evaluated later without changing the contract.
- Falsification thresholds and sample sizes are authored assumptions, not guarantees of statistical power.
- The distinctness gate rewards lower lexical redundancy only when documented-cause recall is preserved; it does not reward novelty by itself.
- Citation status is deliberately narrow: exact brief support is auditable, while paraphrases and external evidence require human review.
- The facilitation gate inherits every omission and wording bias in its authored recall list.

See [the method and limitations](docs/METHOD.md) and [the rigorous backlog](docs/BACKLOG.md).

## Repository structure

```text
riskcouncil/       personas, debate, moderation, comparison, falsification, distinctness, citations, facilitation, reporting
tests/             deterministic workflow, intervention, falsification, distinctness, citation, and facilitation tests
data/              documented synthetic launch fixture
docs/              method, limitations, and evidence-driven backlog
.github/           CI for Python 3.11–3.13
```

## License

MIT

