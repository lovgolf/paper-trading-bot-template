from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Bar:
    time: str
    open: float
    high: float
    low: float
    close: float
    volume: float = 0.0


@dataclass(frozen=True)
class Order:
    """A request to BUY with a protective stop. The risk manager decides the size, not the strategy."""
    stop_price: float
    reason: str = ""


@dataclass(frozen=True)
class Fill:
    time: str
    side: str          # buy | sell
    qty: float
    price: float       # after slippage
    fee: float
    reason: str = ""


@dataclass
class Position:
    qty: float
    entry_price: float
    stop_price: float
    entry_time: str
    risk_amount: float  # money risked at entry (equity * risk fraction)
    entry_fee: float = 0.0
