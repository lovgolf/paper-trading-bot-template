import os
import re
import sys
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)
from paper_bot import Bar, PaperBroker, RiskManager, SmaCross, SyntheticFeed, run, Strategy, Order  # noqa: E402


class Risk(unittest.TestCase):
    def test_one_percent_risk(self):
        rm = RiskManager(max_position_fraction=1.0)
        qty = rm.size(10_000, entry_price=100, stop_price=95)
        self.assertAlmostEqual(qty * 5, 100.0)  # losing 5 per unit on qty units = 1% of 10,000

    def test_cap_and_bad_stop(self):
        rm = RiskManager(max_position_fraction=0.25)
        self.assertAlmostEqual(rm.size(10_000, 100, 99.99) * 100, 2500.0)  # tight stop is capped at 25% of equity
        self.assertEqual(rm.size(10_000, 100, 101), 0.0)

    def test_refuses_big_risk(self):
        with self.assertRaises(ValueError):
            RiskManager(risk_fraction=0.10)

    def test_halts_on_drawdown(self):
        rm = RiskManager(max_drawdown_fraction=0.2)
        rm.update(10_000)
        rm.update(7_900)
        self.assertTrue(rm.halted)
        self.assertEqual(rm.size(7_900, 100, 95), 0.0)


class Broker(unittest.TestCase):
    def test_costs_on_round_trip(self):
        b = PaperBroker(cash=1000, fee_rate=0.001, slippage_rate=0.001)
        bar = Bar("t", 100, 100, 100, 100)
        self.assertTrue(b.buy(bar, 5, 90, 50))
        b.sell(bar, 100, "x")
        self.assertLess(b.cash, 1000)  # same price in and out, so only costs remain

    def test_stop_gap_fills_at_open(self):
        b = PaperBroker(cash=1000, fee_rate=0, slippage_rate=0)
        b.buy(Bar("1", 100, 100, 100, 100), 5, 95, 25)
        self.assertTrue(b.check_stop(Bar("2", 90, 91, 89, 90)))
        self.assertEqual(b.fills[-1].price, 90)


class Always(Strategy):
    def __init__(self):
        self.n = 0

    def on_bar(self, bar, in_position):
        self.n += 1
        return Order(stop_price=bar.close * 0.97) if (not in_position and self.n == 3) else None


class Runner(unittest.TestCase):
    def test_entry_fills_next_open(self):
        bars = [Bar(str(i), 100 + i, 101 + i, 99 + i, 100 + i) for i in range(10)]
        b = PaperBroker(cash=10_000, fee_rate=0, slippage_rate=0)
        run(bars, Always(), RiskManager(), b)
        buy = next(f for f in b.fills if f.side == "buy")
        self.assertEqual(buy.time, "3")        # signal on bar "2" (3rd bar), fill at bar "3"
        self.assertEqual(buy.price, 103)

    def test_demo_runs_and_reports(self):
        res = run(SyntheticFeed(n=1500, seed=5), SmaCross())
        for k in ("trades", "end_equity", "net_pnl", "fees_paid"):
            self.assertIn(k, res)
        self.assertGreater(res["trades"], 0)


class NoLiveTrading(unittest.TestCase):
    def test_package_has_no_key_or_signing_code(self):
        banned = re.compile(r"private_key|secret|wallet|keypair|sign_transaction|api_key|seed_phrase|mnemonic|requests\.post|urlopen|socket", re.I)
        pkg = os.path.join(ROOT, "paper_bot")
        for name in os.listdir(pkg):
            if name.endswith(".py"):
                with open(os.path.join(pkg, name)) as fh:
                    text = fh.read()
                self.assertIsNone(banned.search(text), f"{name} contains live-trading or key-handling code")


if __name__ == "__main__":
    unittest.main()
