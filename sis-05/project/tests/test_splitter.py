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
