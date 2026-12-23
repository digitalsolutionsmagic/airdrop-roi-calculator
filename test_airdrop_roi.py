import unittest
from decimal import Decimal as D

from airdrop_roi import calculate


def rows(*items):
    return list(enumerate(items, start=2))


class AirdropRoiTests(unittest.TestCase):
    def test_fees_are_added_per_project_and_claims_valued_at_receipt(self):
        costs = rows({"project": "A", "date": "d", "type": "gas", "usd": "12.50"},
                     {"project": "A", "date": "d", "type": "bridge", "usd": "29.50"})
        claims = rows({"project": "A", "date": "d", "qty": "130", "price_at_receipt_usd": "0.50"})
        table, problems = calculate(costs, claims)
        a = table[0]
        self.assertEqual((a["spent"], a["received"], a["net"]), (D("42.00"), D("65.00"), D("23.00")))
        self.assertEqual(a["roi_pct"], D("54.8"))
        self.assertEqual(problems, [])

    def test_missing_price_is_flagged_and_not_counted(self):
        costs = rows({"project": "G", "date": "d", "type": "gas", "usd": "9"})
        claims = rows({"project": "G", "date": "d", "qty": "40", "price_at_receipt_usd": ""})
        table, problems = calculate(costs, claims)
        self.assertEqual(table[0]["received"], D(0))
        self.assertEqual(table[0]["roi_pct"], D("-100.0"))
        self.assertIn("price at receipt is missing", problems[0])

    def test_claim_without_any_cost_row_still_listed(self):
        claims = rows({"project": "Z", "date": "d", "qty": "10", "price_at_receipt_usd": "2"})
        table, _ = calculate([], claims)
        self.assertEqual(table[0]["project"], "Z")
        self.assertIsNone(table[0]["roi_pct"])
        self.assertEqual(table[0]["received"], D("20"))

    def test_bad_cost_row_is_reported(self):
        costs = rows({"project": "A", "date": "d", "type": "gas", "usd": "twelve"})
        _, problems = calculate(costs, [])
        self.assertIn("not a valid amount", problems[0])


if __name__ == "__main__":
    unittest.main()
