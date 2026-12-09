"""AlpacaProvider for the chain snapshot (2026-12-09). Offline: alpaca_options is stubbed."""
import datetime as dt
import os
import sqlite3
import sys
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from trading_ops import alpaca_options as alp, snapshot  # noqa: E402

ENV = {"ALPACA_API_KEY_ID": "PK", "ALPACA_API_SECRET_KEY": "s"}


def rows(*occs):
    snap = {"latestQuote": {"bp": 1.0, "ap": 1.1}, "greeks": {"delta": -0.2}, "impliedVolatility": 0.19, "dailyBar": {"v": 7}}
    return [alp.row_from_snapshot(o, snap) for o in occs]


def test_provider_maps_chain_and_expirations():
    with mock.patch.dict(os.environ, ENV), mock.patch.object(alp, "stock_last", return_value=724.0), \
            mock.patch.object(alp, "chain", side_effect=[
                rows("SPY261218C00720000", "SPY261231C00725000", "SPYW261218C00720000"),
                rows("SPY261218P00700000", "SPY261218C00740000", "SPY261219P00700000")]):
        p = snapshot.AlpacaProvider()
        assert p.expirations("SPY") == ["2026-12-18", "2026-12-31"]
        qs = p.chain("SPY", "2026-12-18")
    assert [(q.right, q.strike) for q in qs] == [("P", 700.0), ("C", 740.0)]
    assert qs[0].bid == 1.0 and qs[0].iv == 0.19 and qs[0].delta == -0.2 and qs[0].open_interest is None
    assert p.name == "alpaca-indicative"


def test_provider_needs_keys():
    with mock.patch.dict(os.environ, {"ALPACA_API_KEY_ID": "", "ALPACA_API_SECRET_KEY": ""}):
        try:
            snapshot.AlpacaProvider()
            assert False
        except RuntimeError as e:
            assert "ALPACA_API_KEY_ID" in str(e)
