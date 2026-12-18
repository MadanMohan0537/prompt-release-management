import unittest

from promptharbor.cli import demo
from promptharbor.replay import ReplayOutcome, paired_replay_experiment, paired_replay_report


def matched(count=20, drop=0.0):
    rows = []
    for index in range(count):
        rows.extend((ReplayOutcome(f"r-{index}", "stable", 0.8), ReplayOutcome(f"r-{index}", "candidate", 0.8 - drop)))
    return rows


class PairedReplayTests(unittest.TestCase):
    def test_mix_shift_false_rollback_is_avoided(self):
        result = paired_replay_experiment()
        self.assertEqual("rollback", result["live_unpaired_decision"])
        self.assertEqual("continue", result["mix_shift_control"]["decision"])
        self.assertEqual(0, result["mix_shift_control"]["observed_paired_drop"])
        self.assertTrue(result["acceptance_passed"])

    def test_seeded_paired_regression_rolls_back(self):
        result = paired_replay_experiment()["seeded_regression"]
        self.assertEqual(40, result["paired_request_denominator"])
        self.assertEqual(0.2, result["observed_paired_drop"])
        self.assertEqual("rollback", result["decision"])

    def test_unmatched_request_creates_evidence_hold(self):
        result = paired_replay_report(matched()[:-1], "stable", "candidate")
        self.assertEqual("evidence_hold", result["decision"])
        self.assertEqual(1, result["unmatched_request_denominator"])
        self.assertEqual(["r-19"], result["unmatched_request_ids"])

    def test_small_matched_cohort_reports_exact_gap(self):
        result = paired_replay_report(matched(7), "stable", "candidate")
        self.assertEqual("insufficient_data", result["decision"])
        self.assertEqual(13, result["additional_pairs_needed"])

    def test_duplicate_unknown_and_invalid_outcomes_fail_closed(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            paired_replay_report(matched() + [matched()[0]], "stable", "candidate")
        with self.assertRaisesRegex(ValueError, "unexpected"):
            paired_replay_report(matched() + [ReplayOutcome("x", "other", 0.8)], "stable", "candidate")
        for value in (-0.1, 1.1, float("nan")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                ReplayOutcome("x", "stable", value)

    def test_policy_parameters_are_validated(self):
        with self.assertRaises(ValueError):
            paired_replay_report([], "same", "same")
        with self.assertRaises(ValueError):
            paired_replay_report([], "stable", "candidate", minimum_pairs=1)
        with self.assertRaises(ValueError):
            paired_replay_report([], "stable", "candidate", alpha=1)

    def test_demo_exports_paired_replay_evidence(self):
        report, _ = demo()
        self.assertTrue(report["paired_replay_canary"]["acceptance_passed"])


if __name__ == "__main__":
    unittest.main()
