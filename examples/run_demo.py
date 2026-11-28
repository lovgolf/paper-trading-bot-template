"""Run the template on synthetic data: python examples/run_demo.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from paper_bot import SmaCross, SyntheticFeed, run  # noqa: E402

for seed in range(3):
    print(f"seed {seed}:", run(SyntheticFeed(n=2000, seed=seed), SmaCross(10, 30)))
print("Random data has no edge: any profit above is luck, and fees and slippage pull the average down. That is the honest baseline.")
