import unittest

from promptharbor.core import Bundle, Registry, ToolReplay, preview_tool_rollback


def contract(required=("q",), q_type="string", *, additional=False):
    return [{"name": "search", "schema": {
        "type": "object",
        "properties": {name: {"type": q_type} for name in required},
        "required": list(required),
        "additionalProperties": additional,
    }}]


class RollbackCompatibilityTests(unittest.TestCase):
    def test_renamed_required_argument_blocks_rollback(self):
        report = preview_tool_rollback(
            contract(), contract(("query",)), [ToolReplay("search", {"q": "facts"}, "case-1")]
        )
        self.assertEqual("block", report["decision"])
        self.assertEqual("new_required_argument", report["static_issues"][0]["kind"])
        self.assertEqual(["case-1"], report["failed_replay_ids"])

    def test_compatible_contract_and_replay_allow_rollback(self):
        report = preview_tool_rollback(
            contract(), contract(), [ToolReplay("search", {"q": "facts"}, "case-1")]
        )
        self.assertEqual("allow", report["decision"])
        self.assertEqual(0, report["static_issue_count"])
        self.assertEqual(0, report["replay_failures"])

    def test_type_change_is_explained_and_replayed(self):
        report = preview_tool_rollback(
            contract(), contract(q_type="integer"), [ToolReplay("search", {"q": "facts"}, "case-1")]
        )
        self.assertEqual("argument_type_changed", report["static_issues"][0]["kind"])
        self.assertIn("must be integer", report["replay_cases"][0]["errors"][0])

    def test_removed_tool_blocks(self):
        report = preview_tool_rollback(contract(), [], [ToolReplay("search", {"q": "facts"}, "case-1")])
        self.assertEqual("removed_tool", report["static_issues"][0]["kind"])
        self.assertEqual(1, report["replay_failures"])

    def test_registry_preview_is_audited_with_denominators(self):
        registry = Registry()
        registry.register("1.0.0", Bundle("old", {}, {}, contract()), "pm", "stable")
        registry.register("2.0.0", Bundle("new", {}, {}, contract(("query",))), "pm", "rename")
        report = registry.preview_rollback("1.0.0", "2.0.0", [ToolReplay("search", {"q": "facts"}, "case-1")])
        event = registry.audit[-1]
        self.assertEqual("block", report["decision"])
        self.assertEqual("rollback_compatibility_preview", event["event"])
        self.assertEqual(1, event["replay_total"])
        self.assertEqual(1, event["replay_failures"])

    def test_invalid_and_duplicate_contracts_are_rejected(self):
        with self.assertRaises(ValueError):
            preview_tool_rollback([{"name": "search"}], [], [])
        with self.assertRaises(ValueError):
            preview_tool_rollback(contract() + contract(), contract(), [])


if __name__ == "__main__":
    unittest.main()
