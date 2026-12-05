![banner](assets/banner.png)

# paper-trading-bot-template

A clean, small skeleton for building a **paper-trading** bot (simulated money only).

```
data feed  ->  strategy  ->  risk manager  ->  paper broker
 (bars)      (what/when)    (how much: 1%)    (pretend fills + costs)
```

## There is no live trading code here

No wallet, no signing, no API keys, no exchange client, no order-sending code. The only network-free feeds are a CSV
reader and a synthetic generator. A test (`NoLiveTrading` in `tests/test_paper_bot.py`) fails if the package ever
contains key-handling or network-sending code. If you later want live trading, that is a separate, serious project
that needs its own security review. It is deliberately not part of this template.

## The parts

| File | Job |
|---|---|
| `paper_bot/feed.py` | Yields bars oldest-first. `CsvFeed` and `SyntheticFeed` included. |
| `paper_bot/strategy.py` | `Strategy` interface (`on_bar`, `should_exit`) and an example `SmaCross`. Strategies never size trades. |
| `paper_bot/risk.py` | `RiskManager`: sizes each trade so the stop loses about **1% of equity**, caps position size, halts new trades after a drawdown limit, and refuses a risk setting above 2%. |
| `paper_bot/broker.py` | `PaperBroker`: fills at the **next bar's open**, charges fees and slippage, gap-aware stops, never fills at a candle's high or low. |
| `paper_bot/runner.py` | The loop that ties it together. |

## Quick start

Python 3.9+, standard library only.

```bash
git clone https://github.com/lovgolf/paper-trading-bot-template
cd paper-trading-bot-template
python -m unittest discover -s tests -v
python examples/run_demo.py
```

Write your own strategy:

```python
from paper_bot import Strategy, Order, CsvFeed, run

class MyStrategy(Strategy):
    def on_bar(self, bar, in_position):
        if not in_position and bar.close > 123.0:          # your rule here
            return Order(stop_price=bar.close * 0.97, reason="my rule")
    def should_exit(self, bar):
        return bar.close < 120.0

print(run(CsvFeed("my_bars.csv"), MyStrategy()))           # CSV header: time,open,high,low,close,volume
```

## Why these defaults

- **1% risk per trade** keeps one bad trade survivable. Ten losses in a row costs roughly 10%, not everything.
- **Next-bar-open fills** because you can't trade on a close you only see after it happens.
- **Costs on by default** (0.1% fee and 0.1% slippage per side). Free trading in a simulation is the most common reason a
  paper result doesn't survive contact with reality.

## Disclaimer

For education and research only. **Not financial advice.** No profit is promised or implied. The example strategy has no
proven edge, and on random data it is expected to do no better than luck minus costs. Paper results are usually better than live results.

## More free tools

Read-only research tools from the same author. None of them trade, sign or need a wallet.

- [solana-token-safety-check](https://github.com/lovgolf/solana-token-safety-check): mint/freeze authority, transfer fee, LP locked %, top holders for any Solana token
- [liquidity-volume-check](https://github.com/lovgolf/liquidity-volume-check): 24h volume vs pool liquidity, with a wash-volume warning
- [trading-repo-safety-scanner](https://github.com/lovgolf/trading-repo-safety-scanner): scan a "free trading bot" repo for key-stealing code before you run it
- [backtest-fee-reality-check](https://github.com/lovgolf/backtest-fee-reality-check): see how fees and slippage turn a "winning" backtest into a loser
- [lookahead-bias-checker](https://github.com/lovgolf/lookahead-bias-checker): find backtests that secretly use tomorrow's price
- [awesome-solana-token-safety](https://github.com/lovgolf/awesome-solana-token-safety): free checks to run before buying a Solana token, and their limits
- [solana-rugcheck-toolkit](https://github.com/lovgolf/solana-rugcheck-toolkit) · [honest-crypto-backtester](https://github.com/lovgolf/honest-crypto-backtester) · [crypto-trading-research-notes](https://github.com/lovgolf/crypto-trading-research-notes)

## License

MIT, see [LICENSE](LICENSE).
