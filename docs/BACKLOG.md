# Feature backlog

Status reflects this repository, not the wider product vision.

| Priority | Feature | User problem | Behavior | Dependencies | Success test | Risks / tradeoffs | Status |
|---|---|---|---|---|---|---|---|
| P0 | Versioned release workflow | Teams cannot reconstruct what changed | Register bundles, rationale, evidence, approval and diff | Python stdlib | Unapproved or stale release is rejected | Process can feel heavy for experiments | Shipped |
| P1 | Configuration bundle promotion | Prompt-only versions miss behavioral dependencies | Digest prompt, model, retrieval and tools with explicit scope | Canonical JSON + SHA-256 | 4/4 scoped mutations invalidate evidence | Broad scope slows safe tiny edits; narrow scope can hide coupling | Shipped |
| P1 | Sequential canary statistics | Small cohorts trigger noisy rollbacks | Require per-cohort sample floors, one-sided confidence evidence, family-error spending, and a maximum-look hold | Python statistics primitives | Noisy point drop stays live; severe regression rolls back; 200 null trials stay within 5% budget | Normal approximation can miscalibrate bounded/dependent data; conservative budget slows detection | **Shipped** |
| P1 | Segment guardrails | Aggregate quality hides harm to a locale or plan | Compare predeclared candidate/stable slices using per-segment sample floors, confidence bounds, and an error budget divided across looks and segments | Synthetic segment labels, variance estimates, minimum counts | Aggregate stays within tolerance while the seeded 26-point enterprise regression triggers rollback; denominators and failed segments enter the audit event | Segment labels can be sensitive or wrong; sparse cells delay decisions and multiplicity reduces power | **Shipped** |
| P2 | Rollback compatibility preview | Old prompt may not match new tool schemas | Compare stored/current tool contracts and replay sanitized historical calls before offering rollback | JSON-Schema subset + stored replay cases | Renamed required argument is blocked; unchanged control passes; failures retain denominators | Static and replay checks cannot prove semantic compatibility; replay data needs privacy review | **Shipped** |
| P2 | Tamper-evident audit chain | Mutable logs weaken compliance evidence | Hash-chain events and sign release attestations | Key management | Modified historical event fails verification | Operational burden and key rotation | Explored |
| P2 | Approval policy as code | One reviewer is insufficient for high-risk surfaces | Match risk tier to reviewer roles and quorum | Identity provider, policy file | High-risk release cannot bypass required specialties | Role sprawl can slow releases | Explored |
| P3 | Cost and latency budgets | Quality-only promotion can raise serving cost | Evaluate multi-objective thresholds during canary | Token, latency telemetry | Candidate exceeding budget cannot graduate | Optimizing metrics may reduce quality | Explored |
| P3 | Evidence expiry | Old evidence may predate distribution shifts | Expire by time or monitored drift signal | Clock, drift detector | Expired evidence blocks promotion | Re-evaluation cost and alert fatigue | Explored |
| P3 | Emergency release mode | Incidents sometimes require rapid edits | Time-bound override with two-person approval and mandatory retrospective | Identity and incident system | Override expires and creates follow-up record | Can become routine bypass if poorly governed | Explored |

## Newly evaluated extensions

| Priority | Feature | User problem | Behavior | Dependencies | Success test | Risks / tradeoffs | Status |
|---|---|---|---|---|---|---|---|
| P1 | Paired replay canary | Aggregate scores can move because traffic mix changes | Replay identical request keys through stable and candidate bundles, require complete pairs, and decide from paired confidence evidence | Privacy-reviewed replay corpus, deterministic runner | A seeded 20-point live mix shift no longer causes a false rollback across 40 matched pairs, while a genuine 20-point paired regression still rolls back | Replays can be stale, biased, and retain sensitive content; matching controls mix rather than representativeness | **Shipped** |
| P2 | Metric freshness contract | A statistically sound decision can still use delayed or partial telemetry | Require metric timestamp, completeness, and cohort coverage before every look | Telemetry metadata | Stale or partial metric fixture produces an evidence hold | Extra holds can slow incident response | Planned |
| P2 | Harm-weighted guardrail | Mean quality can hide a few severe failures | Combine predeclared severity weights with a hard critical-event ceiling | Reviewed severity rubric | One seeded critical regression blocks despite a stable mean | Weights invite gaming and require governance | Planned |
| P1 | Segment registry and consent policy | Free-form segment strings can create undeclared surveillance or post-hoc slicing | Require an approved segment catalog with purpose, lawful basis, owner, retention, and allowed metrics before collection | Governance registry, identity, retention enforcement | Every seeded undeclared or expired segment is rejected before telemetry is accepted | Registry compliance does not make segmentation ethical or representative | Planned |
| P2 | Hierarchical segment evidence | Flat Bonferroni correction loses power across many related slices | Report global, parent, and child evidence with a predeclared hierarchical testing plan | Segment taxonomy, statistical review | Detect a seeded child regression while the null hierarchy stays within its declared error budget | More complex analysis is harder to audit and can be misconfigured | Planned |
| P2 | Segment drift and coverage monitor | A once-valid segment guardrail can silently lose coverage as traffic changes | Track cohort share, missing labels, and sample-gap forecasts before a canary begins | Traffic baseline, label-quality telemetry | A seeded coverage collapse creates a hold before promotion rather than an underpowered pass | Holds may disproportionately block small or emerging segments | Planned |

Next slice: metric freshness contract, because a statistically sound canary can
still act on delayed, incomplete, or poorly covered telemetry. Require explicit
timestamps, completeness, and cohort coverage before every decision look.

