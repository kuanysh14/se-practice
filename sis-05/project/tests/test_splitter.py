"""Baseline unit tests for Campus Expense Splitter."""

import unittest
from splitter import split_expense


class TestSplitExpense(unittest.TestCase):
    def test_equal_split_even(self):
        result = split_expense(120.0, ["Ali", "Dana", "Timur"], mode="equal")
        self.assertEqual(result, {"Ali": 40.0, "Dana": 40.0, "Timur": 40.0})

    def test_exact_split_valid(self):
        result = split_expense(
            100.0,
            ["Ali", "Dana"],
            mode="exact",
            exact_amounts={"Ali": 65.0, "Dana": 35.0},
        )
        self.assertEqual(result, {"Ali": 65.0, "Dana": 35.0})

    def test_weighted_split_valid(self):
        result = split_expense(
            100.0,
            ["Ali", "Dana"],
            mode="weighted",
            weights="3,1",
        )
        self.assertEqual(result, {"Ali": 75.0, "Dana": 25.0})

    def test_unsupported_mode_raises(self):
        with self.assertRaises(ValueError):
            split_expense(50.0, ["Ali"], mode="random")


if __name__ == "__main__":
    unittest.main()

class TestRiskMitigations(unittest.TestCase):
    def test_R1_rejects_expression_and_non_finite_weights(self):
        # eval() would evaluate "1+1" to 2.0 instead of rejecting non-numeric expressions
        with self.assertRaises(ValueError):
            split_expense(100.0, ["Ali", "Dana"], mode="weighted", weights="1+1,2")
        with self.assertRaises(ValueError):
            split_expense(100.0, ["Ali", "Dana"], mode="weighted", weights="nan,1")
        with self.assertRaises(ValueError):
            split_expense(100.0, ["Ali", "Dana"], mode="weighted", weights="inf,1")
        with self.assertRaises(ValueError):
            split_expense(100.0, ["Ali", "Dana"], mode="weighted", weights="3,-1")

    def test_R2_rejects_invalid_total_and_participants(self):
        with self.assertRaises(ValueError):
            split_expense(100.0, [], mode="equal")
        with self.assertRaises(ValueError):
            split_expense(-50.0, ["Ali", "Dana"], mode="equal")
        with self.assertRaises(ValueError):
            split_expense(0.0, ["Ali", "Dana"], mode="equal")
        with self.assertRaises(ValueError):
            split_expense(float("nan"), ["Ali", "Dana"], mode="equal")
        with self.assertRaises(ValueError):
            split_expense(90.0, ["Ali", "Ali", "Dana"], mode="equal")
