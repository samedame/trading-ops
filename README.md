# trading-ops

Measurement, sizing and journaling for your bot fleet. It records and checks; it never places an order.

| Piece | File | What it does |
|---|---|---|
| Ledger | `trading_ops/ledger.py` | One SQLite file for signals, trades, fills (with slippage), chain snapshots and events. |
| Sizing | `trading_ops/sizing.py` | Fixed-fractional contract counts, cash-secured collateral, whole-share rounding. Reads `ACCOUNT_CAPITAL_USD`, else the account total in `config/capital.json`; refuses to run if neither is set. |
| Snapshotter | `trading_ops/snapshot.py` | Stores SPY/QQQ/IWM option chains (yfinance or Tradier) and reads the H8 put ladder in bp of notional. Manual only: options-data-journal is the daily snapshotter. |
| IBS import | `trading_ops/ibs_import.py` | Loads the IBS callout bot's closed trades into the ledger in bp, valued at the next open as the bot's own rule fills them. |
| Scorecard | `trading_ops/scorecard.py` | Per-bot live-vs-backtest verdict using the thresholds your own verdicts set. |
| Cost priors | `config/cost_priors.json` | Expected bid/ask crossing cost per one-lot by structure (from real SPY chains, 2010-2023). Fills carry `expected_cost_per_lot`; the scorecard compares actual vs prior and shows break-even win rate and expectancy in R. |
| Benchmark ledger | `trading_ops/benchmark.py`, `docs/BENCHMARK.md` | Your real account against a shadow VOO funded with the same dollars (time-weighted and money-weighted, T-bill line, after-tax estimate). Enforces the rule that no "beating the S&P 500" claim is allowed unless you are ahead after fees and tax. Account files stay in git-ignored `ledger/benchmark/`. |
| Freeze | `trading_ops/freeze.py` | 90-day build-freeze tracker with an auditable exception log. |
| Docs | `docs/` | Evidence gates, redundancy map, runbook. |

Start with `docs/RUNBOOK.md`.

```
pip install -r requirements.txt
python -m pytest -q
python -m trading_ops init
python -m trading_ops scorecard
```

Python 3.10+. Only the snapshotter needs third-party packages.

Not investment advice. The thresholds are copied from your project's verdicts; they are minimum bars, not promises.

## Chain snapshot provider: Alpaca (2026-12-09)

Tradier market data now needs a funded account. `scripts/resolve_provider.py` picks, in order: `tradier` when
`TRADIER_TOKEN` is set, else **`alpaca`** when the repo secrets `ALPACA_API_KEY_ID` and `ALPACA_API_SECRET_KEY` are set
(free paper account, no deposit), else `yfinance` only if `PROVIDER_ALLOW_FALLBACK=1`, else it fails loudly.
Alpaca rows are stored with `source = alpaca-indicative`: free-plan option bid/ask are derived from OPRA, not exchange
quotes, and open interest is NULL. Greeks and IV come from Alpaca; VIX from yfinance.
