"""Routing regressions using local data and synthetic availability."""

import copy
import unittest

from route import check, load_policy, rank


class RoutingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.policy, cls.profiles = load_policy()

    def rows(self, task):
        return rank(self.policy, self.profiles, task)

    def test_ordinary_work_and_previous_dispatches(self):
        for name in ("coordination", "research", "routine_implementation", "routine_debugging",
                     "testing", "cross_repository_integration", "full_stack", "ui"):
            with self.subTest(task=name):
                rows = self.rows(name)
                self.assertEqual(rows[0]["key"], "helium")
                self.assertEqual(check(rows, "gemini-helium", ["gemini-helium"])["tier"], "economy")
                with self.assertRaises(ValueError):
                    check(rows, "gemini-4-neon", ["gemini-4-neon"], authorized=True,
                          evidence="Multiple files and a premium parent")

    def test_absent_and_unrecognized_options_do_not_promote(self):
        with self.assertRaises(ValueError):
            self.rows("unknown")
        with self.assertRaises(ValueError):
            check(self.rows("research"), "gemini-helium", ["gemini-4-neon"])
        with self.assertRaises(ValueError):
            check(self.rows("testing"), "gemini-helium-clone", ["gemini-helium-clone"])

    def test_secondary_model_requires_evidence(self):
        args = self.rows("routine_implementation"), "gemini-4-hydrogen", ["gemini-4-hydrogen"]
        with self.assertRaises(ValueError):
            check(*args)
        self.assertEqual(check(*args, evidence="Constraint and cost comparison verified")["key"], "hydrogen")

    def test_scope_and_authorization_are_independent(self):
        for task, model in (("complex_implementation", "gemini-4-neon"),
                            ("complex_reasoning", "gpt-6.2-sol"),
                            ("exceptional_implementation", "gpt-6.3-astra")):
            args = self.rows(task), model, [model]
            with self.subTest(model=model):
                with self.assertRaises(ValueError):
                    check(*args, evidence="Isolated invariant failed")
                with self.assertRaises(ValueError):
                    check(*args, authorized=True)
                self.assertEqual(check(*args, evidence="Isolated invariant failed",
                                       authorized=True)["tier"], "premium")

    def test_live_order_comes_from_policy(self):
        policy = copy.deepcopy(self.policy)
        policy["routing"]["by_task"]["testing"] = ["grok", "helium"]
        self.assertEqual(rank(policy, self.profiles, "testing")[0]["key"], "grok")


if __name__ == "__main__":
    unittest.main()
