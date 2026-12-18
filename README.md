# PromptHarbor

[![CI](https://github.com/MadanMohan0537/prompt-release-management/actions/workflows/ci.yml/badge.svg)](https://github.com/MadanMohan0537/prompt-release-management/actions/workflows/ci.yml)

PromptHarbor is a dependency-free reference implementation for releasing prompt systems with the controls normally expected of software: semantic versions, configuration diffs, independent approval, evaluation evidence, deterministic canaries, monitoring, and automatic rollback.

> **Project Lab traceability:** Idea 12 — Prompt Change Management. PromptHarbor is the product name; the original title is retained only to prevent duplicate builds.

## Why this exists

A prompt edit is rarely just text. Model parameters, retrieval settings, and tool schemas can change behavior just as much. Reviewing only the prompt creates stale evidence and unsafe releases. PromptHarbor versions these dependencies as one manifest and binds evaluation evidence to its cryptographic digest.

## Shipped MVP

- Semantic-version registry with rationale and unified manifest diffs
- Bundled prompt, model, retrieval, and tool-schema configuration
- Explicit dependency scope, defaulting to all four behavior-changing inputs
- Evaluation evidence bound to an exact SHA-256 manifest digest
- Independent reviewer approval for customer-facing releases
- Deterministic percentage canaries with stable user routing
- Quality-drop monitor with automatic rollback and audit events
- Confidence-aware sequential canary decisions with cohort sample floors, one-sided lower bounds, and a bounded look budget
- Confidence-bounded segment guardrails with declared slices, per-segment sample floors, multiplicity spending, and denominator-rich rollback evidence
- Rollback compatibility preview with explainable tool-schema checks and sanitized historical-call replay
- Paired replay canary with strict request-key matching, unmatched-case evidence holds, paired confidence bounds, and explicit replay denominators
- Explicit insufficient-data gaps and manual-review state after the sequential budget is exhausted
- JSON release report and CSV audit export
- Reproducible synthetic 10% canary; no API keys or paid services
- 44 tests and a Python 3.11–3.13 CI matrix

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python -m unittest discover -s tests -v
python -m promptharbor.cli --json report.json --csv audit.csv
```

The demo registers a stable and candidate bundle, attaches synthetic evaluation evidence, records independent approval, sends 10% of 1,000 deterministic request keys to the candidate, and rolls it back only after the observed quality drop has enough samples and its one-sided confidence bound exceeds the allowed drop.

## Core workflow

1. Register a semantic version and release rationale.
2. Evaluate the exact configuration manifest and attach its digest.
3. Collect approval from someone other than the author.
4. Promote to a bounded canary.
5. Compare candidate and stable quality; roll back only when the confidence-bounded drop exceeds the permitted threshold.
6. Export the audit trail for review.

## Configuration-bundle experiment

The test suite takes valid evidence and independently changes the prompt, model settings, retrieval configuration, and tool schema. All **4/4** scoped changes invalidate the evidence. A control test shows that an intentionally unscoped dependency does not invalidate it. This is useful for narrow edits, but the scope is itself visible and defaults to the safer full manifest.

## Sequential-canary experiment

The predeclared policy requires at least 30 samples in each cohort, limits a canary to 20 statistical looks, and divides a 5% family error budget across those looks. A deterministic 200-trial equal-quality simulation remains within the declared false-rollback budget. A noisy fixture whose point estimate exceeds the 5% drop threshold continues because its confidence bound is inconclusive; the seeded 37-point regression rolls back with 894 stable and 106 candidate samples.

## Segment-guardrail experiment

The frozen fixture declares `standard` and `enterprise` before evaluation. The
standard segment improves enough that the aggregate quality drop stays within
the 5% tolerance, while enterprise quality falls by 26 points. PromptHarbor
requires 20 samples per cohort and divides the sequential error budget across
both segments. It rolls back on the confidence-bounded enterprise regression
and records both cohort denominators. This demonstrates concentrated-regression
detection; it does not validate these segments as lawful or sufficient.

## Rollback-compatibility experiment

The frozen fixture stores a historical `search(q: string)` call, then changes
the current contract to require `query`. The preview identifies the new required
argument, replays the stored call, and blocks rollback with **1/1** replay failure.
An unchanged-contract control is allowed. Static findings, per-case errors, and
denominators remain separate because these checks cannot prove semantic safety.

## Paired-replay experiment

The frozen traffic-mix fixture gives the live stable cohort a mean score of
0.90 and the candidate cohort 0.70. That unmatched comparison would roll back
on a 20-point drop. Replaying the same 40 request keys through both versions
produces a paired drop of zero and correctly continues. A second 40-pair
fixture seeds a genuine 20-point within-request regression and rolls back.
Every request must have both outcomes; unmatched keys create an evidence hold,
and undersized cohorts report the exact additional-pair gap.

## Design boundaries

This is a portfolio-scale policy engine, not a production control plane. Metrics and segment labels are supplied by callers; the demo uses synthetic quality scores. Storage is in memory, authentication is represented by actor strings, approval policy is single-reviewer, and semantic versions are validated but not ordered. Compatibility checking supports a documented JSON-Schema subset and sanitized replays, not live tool execution. Paired replay controls observed cohort mix but cannot repair a stale or biased replay corpus. The normal approximation and Bonferroni look budget are transparent controls, not a substitute for a production experiment design. See [Method and limitations](docs/METHOD.md), [feature backlog](docs/BACKLOG.md), and [rotation progress](docs/PROGRESS.md).

## Repository map

```text
promptharbor/core.py   Registry, evidence, routing, rollback
promptharbor/replay.py Paired request replay and confidence evidence
promptharbor/cli.py    Reproducible end-to-end simulation
tests/                 Policy and behavior tests
docs/                  Method, limitations, prioritized backlog
```

## License

MIT

