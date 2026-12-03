import unittest
from model import generate, metrics, forecast, cooling_savings, investment

class ModelTests(unittest.TestCase):
    def test_data(self):
        d=metrics(generate())
        self.assertEqual(len(d),72)
        self.assertTrue((d.pue>=1).all())
        self.assertTrue(d.uptime.between(0,1).all())
    def test_forecast(self):
        f=forecast(generate())
        self.assertEqual(len(f),18)
        self.assertTrue((f.holdout_mae_mw>=0).all())
    def test_savings(self):
        d=generate()
        self.assertGreaterEqual(cooling_savings(d,1.2),cooling_savings(d,1.5))
    def test_investment(self):
        self.assertEqual(investment(100,25,0,4)["npv"],0)
        self.assertEqual(investment(100,25)["payback_years"],4)
