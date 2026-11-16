# AI PM Project Lab rotation

| Date | Repository | Increment | Evidence | Next repository |
|---|---|---|---|---|
| 2026-10-31 | PromptHarbor | Sequential canary sample floors, confidence-bounded rollback, family-error spending, and maximum-look hold | 23 local tests; deterministic CLI experiment; Python 3.11–3.13 CI | DriftDocket |
| 2026-11-16 | PromptHarbor | Confidence-bounded segment guardrails | 31 tests; aggregate drop held to 4%; seeded enterprise drop of 26 points rolled back; segment denominators preserved | DriftDocket |

This record covers bounded feature increments, not claims of production readiness. PromptHarbor's next internal priority is rollback compatibility preview with stored tool-schema replay; the cross-project rotation continues with DriftDocket.
