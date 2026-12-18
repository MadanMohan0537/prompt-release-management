# AI PM Project Lab rotation

| Date | Repository | Increment | Evidence | Next repository |
|---|---|---|---|---|
| 2026-10-31 | PromptHarbor | Sequential canary sample floors, confidence-bounded rollback, family-error spending, and maximum-look hold | 23 local tests; deterministic CLI experiment; Python 3.11–3.13 CI | DriftDocket |
| 2026-11-16 | PromptHarbor | Confidence-bounded segment guardrails | 31 tests; aggregate drop held to 4%; seeded enterprise drop of 26 points rolled back; segment denominators preserved | DriftDocket |
| 2026-12-02 | PromptHarbor | Rollback compatibility preview with static contract findings and sanitized call replay | 37 tests; renamed required argument blocked with 1/1 replay failure; unchanged control allowed; Python 3.11–3.13 CI | DriftDocket |
| 2026-12-18 | PromptHarbor | Strictly matched paired replay canary with confidence-bounded decisions and unmatched-case holds | 44 tests; 40-pair mix shift avoided a false rollback; separate 40-pair 20-point regression rolled back; exact pairing denominators preserved | DriftDocket |

This record covers bounded feature increments, not claims of production readiness. PromptHarbor's next internal priority is a metric freshness contract; the cross-project rotation continues with DriftDocket.
