"""Privacy-safe paired replay evidence for canary decisions."""
from __future__ import annotations

from dataclasses import dataclass
import math
from statistics import NormalDist, mean, variance


@dataclass(frozen=True)
class ReplayOutcome:
    request_id: str
    version: str
    quality: float

    def __post_init__(self) -> None:
        if not self.request_id.strip() or not self.version.strip():
            raise ValueError("request ID and version are required")
        if not math.isfinite(self.quality) or not 0 <= self.quality <= 1:
            raise ValueError("quality must be finite and between zero and one")


def paired_replay_report(
    outcomes: list[ReplayOutcome], stable_version: str, candidate_version: str,
    *, max_drop: float = 0.05, minimum_pairs: int = 20, alpha: float = 0.05,
) -> dict:
    if not stable_version.strip() or not candidate_version.strip() or stable_version == candidate_version:
        raise ValueError("distinct stable and candidate versions are required")
    if not 0 <= max_drop <= 1 or minimum_pairs < 2 or not 0 < alpha < 1:
        raise ValueError("invalid paired replay policy")
    allowed = {stable_version, candidate_version}
    by_key: dict[tuple[str, str], ReplayOutcome] = {}
    for outcome in outcomes:
        if outcome.version not in allowed:
            raise ValueError(f"unexpected replay version: {outcome.version}")
        key = (outcome.request_id, outcome.version)
        if key in by_key:
            raise ValueError("duplicate request/version replay outcome")
        by_key[key] = outcome
    request_ids = sorted({outcome.request_id for outcome in outcomes})
    paired_ids = [request_id for request_id in request_ids if (request_id, stable_version) in by_key and (request_id, candidate_version) in by_key]
    unmatched_ids = sorted(set(request_ids) - set(paired_ids))
    base = {
        "stable_version": stable_version, "candidate_version": candidate_version,
        "outcome_denominator": len(outcomes), "request_denominator": len(request_ids),
        "paired_request_denominator": len(paired_ids), "unmatched_request_denominator": len(unmatched_ids),
        "unmatched_request_ids": unmatched_ids, "minimum_pairs": minimum_pairs,
        "additional_pairs_needed": max(0, minimum_pairs - len(paired_ids)),
        "max_drop": max_drop, "alpha": alpha,
    }
    if unmatched_ids:
        return {**base, "decision": "evidence_hold", "reason": "every replay request must have stable and candidate outcomes"}
    if len(paired_ids) < minimum_pairs:
        return {**base, "decision": "insufficient_data"}
    deltas = [by_key[(request_id, stable_version)].quality - by_key[(request_id, candidate_version)].quality for request_id in paired_ids]
    observed_drop = mean(deltas)
    standard_error = math.sqrt(variance(deltas) / len(deltas))
    lower_bound = observed_drop - NormalDist().inv_cdf(1 - alpha) * standard_error
    return {
        **base, "decision": "rollback" if lower_bound > max_drop else "continue",
        "observed_paired_drop": round(observed_drop, 6),
        "paired_standard_error": round(standard_error, 6),
        "one_sided_lower_bound": round(lower_bound, 6),
        "limitations": [
            "Matched replay removes observed cohort-mix imbalance, not replay-corpus bias.",
            "Stored requests can become stale and require privacy, consent, and retention review.",
            "Quality labels and the normal approximation remain caller-supplied assumptions.",
        ],
    }


def paired_replay_experiment() -> dict:
    live_unpaired_drop = mean([0.9] * 40) - mean([0.7] * 40)
    null_outcomes = []
    for index in range(40):
        quality = 0.7 if index % 2 else 0.9
        null_outcomes.extend((ReplayOutcome(f"mix-{index:02d}", "stable", quality), ReplayOutcome(f"mix-{index:02d}", "candidate", quality)))
    mix_control = paired_replay_report(null_outcomes, "stable", "candidate")
    regression_outcomes = []
    for index in range(40):
        stable_quality = 0.8 if index % 2 else 0.9
        regression_outcomes.extend((ReplayOutcome(f"regression-{index:02d}", "stable", stable_quality), ReplayOutcome(f"regression-{index:02d}", "candidate", stable_quality - 0.2)))
    regression = paired_replay_report(regression_outcomes, "stable", "candidate")
    return {
        "live_unpaired_drop": round(live_unpaired_drop, 6),
        "live_unpaired_decision": "rollback" if live_unpaired_drop > 0.05 else "continue",
        "mix_shift_control": mix_control, "seeded_regression": regression,
        "acceptance_passed": live_unpaired_drop > 0.05 and mix_control["decision"] == "continue" and mix_control["observed_paired_drop"] == 0 and regression["decision"] == "rollback",
    }
