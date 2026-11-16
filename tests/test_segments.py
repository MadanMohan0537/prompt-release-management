import unittest

from promptharbor.cli import demo
from promptharbor.core import Registry, ReleaseManager, Sample


def manager() -> ReleaseManager:
    result = ReleaseManager(Registry())
    result.stable = "stable"
    result.candidate = "candidate"
    return result


class SegmentGuardrailTests(unittest.TestCase):
    def test_segment_regression_rolls_back(self):
        m = manager()
        samples = (
            [Sample(f"s{i}", "stable", .9, "enterprise") for i in range(30)]
            + [Sample(f"c{i}", "candidate", .6, "enterprise") for i in range(30)]
        )
        report = m.observe_segments_report(samples, ("enterprise",))
        self.assertEqual("rollback", report["decision"])
        self.assertEqual(["enterprise"], report["failed_segments"])
        self.assertIsNone(m.candidate)

    def test_healthy_segment_continues(self):
        m = manager()
        samples = (
            [Sample(f"s{i}", "stable", .85, "standard") for i in range(30)]
            + [Sample(f"c{i}", "candidate", .86, "standard") for i in range(30)]
        )
        self.assertEqual("continue", m.observe_segments_report(samples, ("standard",))["decision"])

    def test_sparse_segment_reports_exact_gaps(self):
        m = manager()
        samples = [Sample(f"s{i}", "stable", .9, "small") for i in range(8)] + [Sample(f"c{i}", "candidate", .8, "small") for i in range(3)]
        row = m.observe_segments_report(samples, ("small",), minimum_segment_samples=20)["segments"][0]
        self.assertEqual("insufficient_data", row["decision"])
        self.assertEqual(12, row["additional_stable_needed"])
        self.assertEqual(17, row["additional_candidate_needed"])

    def test_segment_multiplicity_is_budgeted(self):
        m = manager()
        samples = []
        for segment in ("a", "b"):
            samples += [Sample(f"{segment}s{i}", "stable", .8, segment) for i in range(20)]
            samples += [Sample(f"{segment}c{i}", "candidate", .8, segment) for i in range(20)]
        report = m.observe_segments_report(samples, ("a", "b"))
        self.assertEqual(round(.05 / (20 * 2), 8), report["alpha_per_test"])

    def test_segment_audit_preserves_denominators(self):
        m = manager()
        samples = [Sample(f"s{i}", "stable", .9, "enterprise") for i in range(20)] + [Sample(f"c{i}", "candidate", .5, "enterprise") for i in range(20)]
        m.observe_segments_report(samples, ("enterprise",))
        event = m.registry.audit[-1]
        self.assertEqual("segment_auto_rollback", event["event"])
        self.assertEqual(20, event["segment_evidence"][0]["stable_samples"])
        self.assertEqual(20, event["segment_evidence"][0]["candidate_samples"])

    def test_segment_parameters_are_validated(self):
        m = manager()
        with self.assertRaises(ValueError):
            m.observe_segments_report([], ())
        with self.assertRaises(ValueError):
            m.observe_segments_report([], ("a", "a"))
        with self.assertRaises(ValueError):
            m.observe_segments_report([], ("a",), minimum_segment_samples=1)

    def test_sample_rejects_empty_segment(self):
        with self.assertRaises(ValueError):
            Sample("key", "version", .8, " ")

    def test_demo_catches_hidden_segment_regression(self):
        report, _ = demo()
        self.assertTrue(report["segment_guardrail"]["aggregate_within_tolerance"])
        self.assertTrue(report["segment_guardrail"]["acceptance_passed"])
        self.assertEqual(["enterprise"], report["segment_guardrail"]["decision"]["failed_segments"])


if __name__ == "__main__":
    unittest.main()
