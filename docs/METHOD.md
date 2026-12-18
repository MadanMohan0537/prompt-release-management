# Method and limitations

## Evaluation method

The CLI uses 1,000 deterministic routing keys and an intentionally degraded candidate. Stable samples score 0.92 and candidate samples 0.55. A rollback is expected when the observed candidate drop exceeds 0.05. These values test control behavior; they are not evidence of model quality.

Evidence integrity is tested separately: a passing record is bound to a canonical, sorted JSON manifest digest. Mutating each of the four default dependencies must invalidate the record. An explicit narrow scope is tested as a control.

## Sequential canary rule

The canary decision is predeclared: each stable and candidate cohort needs 30 samples; the observed stable-minus-candidate mean quality drop is compared with a 0.05 tolerance; and rollback occurs only when the one-sided lower confidence bound exceeds that tolerance. Sample variance supplies the standard error. A 5% family error budget is Bonferroni-divided across at most 20 looks; after that, the system requests manual review instead of repeatedly testing.

Acceptance evidence includes three frozen checks: a noisy point drop above 0.05 remains live when its lower bound is inconclusive, a 0.37 seeded regression rolls back, and 200 seeded equal-quality trials remain within the declared 5% false-rollback budget. These tests validate implementation behavior, not universal statistical calibration.

## Segment guardrail rule

Segments must be declared before evaluation. Each stable and candidate segment
cohort needs at least 20 samples in the demo. One statistical look spends the
5% family error budget across both the maximum 20 looks and the number of
declared segments. The same one-sided lower-bound rule then applies within each
segment. Any supported segment whose lower bound exceeds the 5% tolerated drop
causes rollback; an under-covered declared segment produces an evidence hold
with exact sample gaps. The seeded fixture keeps aggregate drop at 4% while the
enterprise segment drops 26 points, so only the segment guardrail catches it.

## Rollback compatibility rule

Before offering an older bundle, PromptHarbor compares its stored tool contracts
with the current contracts. Removed tools, newly required arguments, and changed
argument types are blocking static findings. Sanitized historical calls are then
validated against the current contract; every case records its identifier,
result, and errors. Any static finding or replay failure blocks the preview.

The frozen experiment renames required argument `q` to `query`. The static check
finds the new requirement and the stored call fails replay, so rollback is
blocked with 1 failure from 1 case. An unchanged-contract control is allowed.
The threshold was fixed before execution: every seeded breaking change must
block and the compatible control must pass.

## Paired replay rule

Every privacy-reviewed request key must produce exactly one stable and one
candidate quality outcome. Duplicate versions fail closed; missing partners
create an evidence hold rather than silently shrinking the cohort. At least 20
complete pairs are required. PromptHarbor computes stable-minus-candidate
quality per request, the mean paired drop, its standard error, and a one-sided
95% lower bound. Rollback occurs only when that lower bound exceeds the fixed
5% tolerated drop.

The frozen mix-shift control contains 40 complete pairs. Unmatched live cohort
means differ by 20 points and would roll back, but matched replay shows zero
within-request drop and continues. A separate 40-pair fixture with a genuine
20-point drop rolls back. These fixtures validate routing of evidence, not the
privacy, freshness, or representativeness of a production replay corpus.

## Assumptions

- The caller supplies trustworthy, comparable metric samples.
- Route keys are stable and non-sensitive before hashing.
- One independent approval is sufficient for this demo.
- Bundle dictionaries contain JSON-serializable data.

## Limitations and risks

- In-memory state disappears at process exit; production use needs transactional durable storage.
- Actor names are not authenticated identities and audit events are not tamper-evident.
- Normal-approximation bounds can be inaccurate for bounded, highly skewed, dependent, or nonstationary quality scores.
- Bonferroni control is conservative and assumes a predeclared maximum number of looks; adaptive traffic and overlapping samples need a stronger sequential design.
- The sample floor is a workflow guard, not a power calculation. Production thresholds must reflect minimum detectable harm and segment prevalence.
- A single aggregate metric can hide subgroup regressions.
- Segment labels may be missing, inaccurate, sensitive, or unlawful to collect. The demo accepts caller-supplied synthetic labels and implements no consent, access, or retention controls.
- Flat multiplicity spending becomes conservative as declared segments grow, and overlapping segments violate simple independence intuitions even though the Bonferroni bound remains conservative.
- Passing declared segments does not cover undeclared or intersectional harms; post-hoc segment hunting also invalidates the predeclared error budget.
- Narrow dependency scopes reduce retesting but can legitimize stale evidence when chosen incorrectly.
- Compatibility supports only object properties, required fields, primitive types, and `additionalProperties: false`; it does not execute tools, resolve schema references, or prove semantic compatibility.
- Replay quality depends on representative, privacy-reviewed historical calls; stale or sparse cases can miss real failures.
- Paired analysis controls observed request mix only. It cannot correct replay-corpus selection bias, label error, model nondeterminism, or behavior changes outside stored requests.
- Request identifiers must be pseudonymous and governed by consent, access, retention, and deletion policies; this reference implementation does not enforce those controls.

## Success criteria for this MVP

- Every promoted version has current passing evidence and independent approval.
- 4/4 scoped configuration mutations invalidate existing evidence.
- A synthetic harmful candidate receives a bounded cohort and is automatically removed.
- Inconclusive or undersized canaries do not roll back, and repeated looks cannot exceed the declared budget.
- A seeded segment regression rolls back even when aggregate quality remains within tolerance, with cohort denominators preserved.
- A renamed required tool argument blocks rollback in both static and replay checks, while an unchanged-contract control passes.
- A traffic-mix shift does not trigger rollback on matched replay evidence, while a genuine seeded paired regression does.
- The full decision trail exports without external services.

