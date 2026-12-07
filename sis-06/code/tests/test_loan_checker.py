"""Common test suite T1-T8 for Campus Equipment Loan Checker."""

import unittest
from loan_logic import check_loan


class TestLoanChecker(unittest.TestCase):
    def test_T1_normal_approved(self):
        res = check_loan("CAM-01", "1", "7", "0")
        self.assertEqual(res.status, "APPROVED")
        self.assertEqual(res.remaining_stock, 1)
        self.assertEqual(res.due_in_days, 7)

    def test_T2_boundary_max_days_exact_stock(self):
        res = check_loan("PROJ-02", "1", "14", "1")
        self.assertEqual(res.status, "APPROVED")
        self.assertEqual(res.remaining_stock, 0)
        self.assertEqual(res.due_in_days, 14)

    def test_T3_boundary_loan_limit_reached(self):
        res = check_loan("CAM-01", "1", "3", "2")
        self.assertEqual(res.status, "REJECTED")
        self.assertEqual(res.reason_code, "LOAN_LIMIT_REACHED")

    def test_T4_invalid_decimal_quantity(self):
        res = check_loan("CAM-01", "2.5", "3", "0")
        self.assertEqual(res.status, "REJECTED")
        self.assertEqual(res.reason_code, "INVALID_INPUT")

    def test_T5_invalid_out_of_range(self):
        res = check_loan("CAM-01", "0", "20", "-1")
        self.assertEqual(res.status, "REJECTED")
        self.assertEqual(res.reason_code, "INVALID_INPUT")

    def test_T6_error_out_of_stock(self):
        res = check_loan("MIC-03", "1", "5", "0")
        self.assertEqual(res.status, "REJECTED")
        self.assertEqual(res.reason_code, "OUT_OF_STOCK")

    def test_T7_error_unknown_item(self):
        res = check_loan("UNKNOWN-99", "1", "5", "0")
        self.assertEqual(res.status, "REJECTED")
        self.assertEqual(res.reason_code, "UNKNOWN_ITEM")

    def test_T8_repeated_stateless_call(self):
        r1 = check_loan("CAM-01", "1", "7", "0")
        r2 = check_loan("CAM-01", "1", "7", "0")
        self.assertEqual(r1, r2)
        self.assertEqual(r2.remaining_stock, 1)


if __name__ == "__main__":
    unittest.main()
