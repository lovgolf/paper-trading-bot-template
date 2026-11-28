"""Paper broker: pretends to fill orders using bar data. Money is simulated; nothing here connects to anything.

Fill model (deliberately pessimistic):
  - orders requested after bar N fill at bar N+1's OPEN, with slippage against you and a fee
  - the protective stop is checked on every bar; if the bar's low reaches it, the fill is min(open, stop) with slippage
  - candle highs and lows are never used as fill prices
"""
from typing import List, Optional

from .types import Bar, Fill, Position


class PaperBroker:
    def __init__(self, cash: float = 10_000.0, fee_rate: float = 0.001, slippage_rate: float = 0.001):
        self.cash = cash
        self.start_cash = cash
        self.fee_rate = fee_rate
        self.slippage_rate = slippage_rate
        self.position: Optional[Position] = None
        self.fills: List[Fill] = []
        self.closed_pnls: List[float] = []

    def equity(self, price: float) -> float:
        return self.cash + (self.position.qty * price if self.position else 0.0)

    def buy(self, bar: Bar, qty: float, stop_price: float, risk_amount: float, reason: str = "") -> bool:
        """Fill a buy at this bar's open (+slippage). Returns False if there is no cash or a position is open."""
        if self.position or qty <= 0:
            return False
        px = bar.open * (1 + self.slippage_rate)
        fee = qty * px * self.fee_rate
        if qty * px + fee > self.cash:
            qty = self.cash / (px * (1 + self.fee_rate))
            fee = qty * px * self.fee_rate
        if qty <= 0:
            return False
        self.cash -= qty * px + fee
        self.position = Position(qty, px, stop_price, bar.time, risk_amount, fee)
        self.fills.append(Fill(bar.time, "buy", qty, px, fee, reason))
        return True

    def sell(self, bar: Bar, raw_price: float, reason: str) -> None:
        pos = self.position
        if not pos:
            return
        px = raw_price * (1 - self.slippage_rate)
        fee = pos.qty * px * self.fee_rate
        self.cash += pos.qty * px - fee
        self.closed_pnls.append(pos.qty * (px - pos.entry_price) - fee - pos.entry_fee)
        self.fills.append(Fill(bar.time, "sell", pos.qty, px, fee, reason))
        self.position = None

    def check_stop(self, bar: Bar) -> bool:
        """Call once per bar while in a position. Returns True if the stop was hit (and the position closed)."""
        if self.position and bar.low <= self.position.stop_price:
            self.sell(bar, min(bar.open, self.position.stop_price), "stop")
            return True
        return False
