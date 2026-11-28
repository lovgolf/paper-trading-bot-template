"""Strategy interface. A strategy looks at COMPLETED bars and may ask to buy or to exit. It never sizes trades
and never talks to the broker directly."""
from collections import deque
from typing import Deque, Optional

from .types import Bar, Order


class Strategy:
    """Subclass this. `on_bar` is called once per completed bar, in order."""

    def on_bar(self, bar: Bar, in_position: bool) -> Optional[Order]:
        """Return an Order to BUY at the next bar's open (with a stop price), or None."""
        return None

    def should_exit(self, bar: Bar) -> bool:
        """Return True to sell at the next bar's open."""
        return False


class SmaCross(Strategy):
    """Example only: buy when the fast average crosses above the slow one, sell when it crosses back.
    Stop = `stop_pct` below the signal close. It is here to show the plumbing. It is not a recommendation."""

    def __init__(self, fast: int = 10, slow: int = 30, stop_pct: float = 0.03):
        assert 0 < fast < slow
        self.fast, self.slow, self.stop_pct = fast, slow, stop_pct
        self.closes: Deque[float] = deque(maxlen=slow + 1)
        self._prev_diff: Optional[float] = None
        self._diff: Optional[float] = None

    def _update(self, bar: Bar) -> None:
        self.closes.append(bar.close)
        if len(self.closes) < self.slow:
            return
        c = list(self.closes)
        diff = sum(c[-self.fast:]) / self.fast - sum(c[-self.slow:]) / self.slow
        self._prev_diff, self._diff = self._diff, diff

    def on_bar(self, bar: Bar, in_position: bool) -> Optional[Order]:
        self._update(bar)
        if in_position or self._prev_diff is None or self._diff is None:
            return None
        if self._prev_diff <= 0 < self._diff:
            return Order(stop_price=bar.close * (1 - self.stop_pct), reason="sma cross up")
        return None

    def should_exit(self, bar: Bar) -> bool:
        # on_bar runs on every bar first, so the averages are already up to date here
        return self._prev_diff is not None and self._diff is not None and self._prev_diff >= 0 > self._diff
