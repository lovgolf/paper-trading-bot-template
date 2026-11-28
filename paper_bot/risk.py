"""Risk manager. Sizes every trade so that hitting the stop loses about `risk_fraction` of equity (default 1%).

    qty = (equity * risk_fraction) / (entry_price - stop_price)

then caps the position at `max_position_fraction` of equity so a very tight stop cannot create a huge position,
and stops opening new trades once drawdown from the peak passes `max_drawdown_fraction`.
"""
from dataclasses import dataclass


@dataclass
class RiskManager:
    risk_fraction: float = 0.01
    max_position_fraction: float = 0.25
    max_drawdown_fraction: float = 0.20
    peak_equity: float = 0.0
    halted: bool = False

    def __post_init__(self):
        if not 0 < self.risk_fraction <= 0.02:
            raise ValueError("risk_fraction must be in (0, 0.02]. This template refuses larger risk per trade.")

    def update(self, equity: float) -> None:
        self.peak_equity = max(self.peak_equity, equity)
        if self.peak_equity and (self.peak_equity - equity) / self.peak_equity >= self.max_drawdown_fraction:
            self.halted = True

    def size(self, equity: float, entry_price: float, stop_price: float) -> float:
        """Quantity to buy, or 0 if the trade is not allowed."""
        if self.halted or entry_price <= 0 or stop_price <= 0 or stop_price >= entry_price:
            return 0.0
        qty = equity * self.risk_fraction / (entry_price - stop_price)
        cap = equity * self.max_position_fraction / entry_price
        return max(0.0, min(qty, cap))
