"""The main loop: feed -> strategy -> risk manager -> paper broker. Returns a small results dict."""
from typing import Iterable, Optional

from .broker import PaperBroker
from .risk import RiskManager
from .strategy import Strategy
from .types import Bar, Order


def run(feed: Iterable[Bar], strategy: Strategy, risk: Optional[RiskManager] = None,
        broker: Optional[PaperBroker] = None) -> dict:
    risk = risk or RiskManager()
    broker = broker or PaperBroker()
    pending_buy: Optional[Order] = None
    pending_exit = False
    last: Optional[Bar] = None
    for bar in feed:
        last = bar
        # 1) act on what was decided at the previous bar's close: fill at THIS bar's open
        if pending_exit and broker.position:
            broker.sell(bar, bar.open, "strategy exit")
        pending_exit = False
        if pending_buy is not None and not broker.position:
            entry_guess = bar.open * (1 + broker.slippage_rate)
            qty = risk.size(broker.equity(bar.open), entry_guess, pending_buy.stop_price)
            risk_amount = qty * (entry_guess - pending_buy.stop_price)
            broker.buy(bar, qty, pending_buy.stop_price, risk_amount, pending_buy.reason)
        pending_buy = None
        # 2) protective stop for this bar
        broker.check_stop(bar)
        # 3) mark to market, then let the strategy look at the completed bar
        risk.update(broker.equity(bar.close))
        order = strategy.on_bar(bar, in_position=broker.position is not None)
        if broker.position and strategy.should_exit(bar):
            pending_exit = True
        elif order is not None:
            pending_buy = order
    if last is not None and broker.position:
        broker.sell(last, last.close, "end of data")
    pnls = broker.closed_pnls
    end = broker.cash
    return {"trades": len(pnls), "start_equity": round(broker.start_cash, 2), "end_equity": round(end, 2),
            "net_pnl": round(end - broker.start_cash, 2),
            "win_rate_pct": round(100 * sum(p > 0 for p in pnls) / len(pnls), 1) if pnls else 0.0,
            "fees_paid": round(sum(f.fee for f in broker.fills), 2), "halted": risk.halted}
