"""Data feeds: anything that yields Bars one at a time, oldest first. A feed only READS data."""
import csv
import math
import random
from typing import Iterator, Protocol

from .types import Bar


class DataFeed(Protocol):
    def __iter__(self) -> Iterator[Bar]: ...


class CsvFeed:
    """Reads a CSV with the header: time,open,high,low,close,volume (volume optional)."""

    def __init__(self, path: str):
        self.path = path

    def __iter__(self) -> Iterator[Bar]:
        with open(self.path, newline="") as f:
            for r in csv.DictReader(f):
                yield Bar(r["time"], float(r["open"]), float(r["high"]), float(r["low"]), float(r["close"]),
                          float(r.get("volume") or 0))


class SyntheticFeed:
    """Random-walk bars for demos and tests. No real market, no edge by construction."""

    def __init__(self, n: int = 1000, seed: int = 1, vol: float = 0.01, start: float = 100.0):
        self.n, self.seed, self.vol, self.start = n, seed, vol, start

    def __iter__(self) -> Iterator[Bar]:
        rng = random.Random(self.seed)
        price = self.start
        for i in range(self.n):
            o = price
            c = o * math.exp(rng.gauss(0, self.vol))
            hi = max(o, c) * (1 + abs(rng.gauss(0, self.vol / 2)))
            lo = min(o, c) * (1 - abs(rng.gauss(0, self.vol / 2)))
            yield Bar(f"bar-{i}", o, hi, lo, c, 1.0)
            price = c
