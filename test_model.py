import unittest,tempfile
from pathlib import Path
from model import assess,seed,load,summarize
LOW=dict(loan_id="SYN-001",ead_inr=100000,monthly_income_inr=50000,monthly_debt_inr=10000,utilization=.2,missed_payments_12m=0,history_months=36)
class TestRisk(unittest.TestCase):
    def test_low(self):self.assertEqual(assess(LOW)["band"],"Low")
    def test_high(self):
        x=assess(dict(LOW,monthly_debt_inr=35000,utilization=.95,missed_payments_12m=2,history_months=8))
        self.assertEqual(x["band"],"High");self.assertEqual(x["score"],100)
    def test_loss(self):self.assertAlmostEqual(assess(LOW)["expected_loss_inr"],100000*.02*.45)
    def test_stress(self):self.assertGreater(assess(LOW,.6)["expected_loss_inr"],assess(LOW,.3)["expected_loss_inr"])
    def test_bad_income(self):
        with self.assertRaises(ValueError):assess(dict(LOW,monthly_income_inr=0))
    def test_non_synthetic(self):
        with self.assertRaises(ValueError):assess(dict(LOW,loan_id="REAL-1"))
    def test_bad_utilization(self):
        with self.assertRaises(ValueError):assess(dict(LOW,utilization=1.1))
    def test_generated_portfolio(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/"loans.csv";seed(f,50);rows=load(f);s=summarize(rows)
            self.assertEqual(s["loans"],50);self.assertEqual(sum(b["count"] for b in s["bands"].values()),50)
            self.assertAlmostEqual(sum(b["expected_loss_inr"] for b in s["bands"].values()),s["expected_loss_inr"])
if __name__=="__main__":unittest.main()
