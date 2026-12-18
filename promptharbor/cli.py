"""Reproducible synthetic release simulation."""
import argparse, csv, json
from pathlib import Path
from .core import Bundle, Evidence, Registry, ReleaseManager, Sample, ToolReplay
from .replay import paired_replay_experiment

def demo() -> tuple[dict, Registry]:
    registry = Registry()
    base = Bundle("Answer with cited facts.", {"name":"local-demo","temperature":0}, {"top_k":3}, [{"name":"search","schema":{"q":"string"}}])
    bad = Bundle("Guess a short answer.", {"name":"local-demo","temperature":1}, {"top_k":1}, [{"name":"search","schema":{}}])
    registry.register("1.0.0", base, "pm", "Initial verified release")
    registry.register("1.1.0", bad, "pm", "Test a shorter response style")
    registry.attach_evidence("1.1.0", Evidence(bad.digest, "synthetic-grounding-v1", .86, 40))
    registry.approve("1.1.0", "risk-reviewer")
    manager = ReleaseManager(registry); manager.stable = "1.0.0"; manager.promote("1.1.0", 10)
    samples = [Sample(str(i), manager.route(str(i)), .55 if manager.route(str(i)) == "1.1.0" else .92) for i in range(1000)]
    decision = manager.observe_report(samples)
    rolled_back = decision["decision"] == "rollback"
    canary_count = sum(s.version == "1.1.0" for s in samples)
    segment_registry = Registry()
    segment_manager = ReleaseManager(segment_registry)
    segment_manager.stable = "stable"
    segment_manager.candidate = "candidate"
    segment_samples = []
    for segment, stable_quality, candidate_quality in (
        ("standard", .82, 1.0),
        ("enterprise", .90, .64),
    ):
        segment_samples.extend(Sample(f"{segment}-s-{i}", "stable", stable_quality, segment) for i in range(40))
        segment_samples.extend(Sample(f"{segment}-c-{i}", "candidate", candidate_quality, segment) for i in range(40))
    aggregate_drop = (
        sum(s.quality for s in segment_samples if s.version == "stable") / 80
        - sum(s.quality for s in segment_samples if s.version == "candidate") / 80
    )
    segment_decision = segment_manager.observe_segments_report(
        segment_samples, ("standard", "enterprise")
    )
    old_contract = Bundle("Use search.", {}, {}, [{"name":"search","schema":{"type":"object","properties":{"q":{"type":"string"}},"required":["q"],"additionalProperties":False}}])
    current_contract = Bundle("Use search.", {}, {}, [{"name":"search","schema":{"type":"object","properties":{"query":{"type":"string"}},"required":["query"],"additionalProperties":False}}])
    compatibility_registry = Registry()
    compatibility_registry.register("2.0.0", old_contract, "pm", "Stored rollback target")
    compatibility_registry.register("3.0.0", current_contract, "pm", "Rename search argument")
    compatibility = compatibility_registry.preview_rollback("2.0.0", "3.0.0", [ToolReplay("search", {"q":"release evidence"}, "stored-search-1")])
    return {"product":"PromptHarbor","stable":"1.0.0","candidate":"1.1.0","requests":len(samples),"canary_requests":canary_count,"rolled_back":rolled_back,"canary_decision":decision,"segment_guardrail":{"aggregate_drop":round(aggregate_drop,6),"aggregate_within_tolerance":aggregate_drop <= .05,"decision":segment_decision,"acceptance_passed":aggregate_drop <= .05 and segment_decision["decision"] == "rollback" and segment_decision["failed_segments"] == ["enterprise"]},"rollback_compatibility":{"decision":compatibility["decision"],"static_issue_count":compatibility["static_issue_count"],"replay_total":compatibility["replay_total"],"replay_failures":compatibility["replay_failures"],"acceptance_passed":compatibility["decision"] == "block" and compatibility["replay_failures"] == 1},"paired_replay_canary":paired_replay_experiment(),"diff":registry.diff("1.0.0","1.1.0")}, registry

def main() -> None:
    p=argparse.ArgumentParser(); p.add_argument("--json", type=Path); p.add_argument("--csv", type=Path); args=p.parse_args()
    report, registry = demo()
    if args.json: args.json.write_text(json.dumps(report, indent=2)+"\n")
    if args.csv:
        with args.csv.open("w", newline="") as f:
            w=csv.DictWriter(f, fieldnames=["at","event","version","actor","digest","score","percent","quality_drop","lower_bound","stable_samples","candidate_samples","look"], extrasaction="ignore"); w.writeheader(); w.writerows(registry.audit)
    print(json.dumps(report, indent=2))
if __name__ == "__main__": main()

