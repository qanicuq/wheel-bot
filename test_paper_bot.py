"""Checks for the round 2 rules (user, 2026-12-12), using fake market data instead of Yahoo.
Run: python -m pytest -q test_paper_bot.py"""
import math
from datetime import date, timedelta
from unittest.mock import patch

import paper_bot
from wheel import SETTINGS

TODAY = date(2027, 1, 6)  # a Wednesday


class FakeData:
    def __init__(self, spot=None, chain=None, ex_div=None, closes=None, divs=None):
        self.spot = spot or {"SPY": 650.0, "QQQ": 600.0, "AAPL": 300.0, "MSFT": 400.0}
        self._chain = chain or []
        self.ex_div = ex_div or {}
        self.closes = closes or {}
        self.divs = divs or {}  # {ticker: [(ex-dividend date, amount per share)]}

    def history(self, t):
        if t in self.closes:
            return self.closes[t]
        n = 800  # weekdays only, about 3 years
        days, d = [], TODAY
        while len(days) < n:
            if d.weekday() < 5:
                days.append(d)
            d -= timedelta(days=1)
        days.reverse()
        return [(dd, self.spot[t]) for dd in days]

    def expirations(self, t):
        return [TODAY + timedelta(days=35)]

    def chain(self, t, exp, kind):
        return [q for q in self._chain if q["t"] == t and q["kind"] == kind]

    def next_earnings(self, t):
        return None

    def next_ex_dividend(self, t, today):
        return self.ex_div.get(t)

    def dividends_between(self, t, after, upto):
        if self.divs.get(t) is None and t in self.divs:
            return None  # Yahoo failed
        return sum(a for d, a in self.divs.get(t, []) if after < d <= upto)


def _state(cash=500_000.0):
    s = paper_bot.new_state(TODAY)
    s["last_run"] = (TODAY - timedelta(days=1)).isoformat()
    for b in s["books"].values():
        b["cash"] = cash
        b["core_shares"] = 1.0  # skip the first-run SPY core purchase
    return s


def _call_position(state, strike=580.0, prem=10.0):
    p = state["books"]["wheel_only"]["positions"]["QQQ"]
    p["shares"], p["basis"] = 100, 590.0
    p["opt"] = {"symbol": "QQQC", "kind": "call", "strike": strike, "exp": (TODAY + timedelta(days=20)).isoformat(),
                "prem": prem, "delta": 0.25}
    return p


def _run(data, state):
    logs = []
    notes, _ = paper_bot.run(data, TODAY, state, lambda *a: logs.append(a))
    return logs, notes


def test_round2_settings():
    assert paper_bot.START_CASH == 500_000
    assert paper_bot.END_DATE == date(2027, 3, 12)
    assert SETTINGS["max_ticker_pct"] == 0.15
    assert paper_bot.IVR_WEEKS == 120


def test_new_books_start_at_500k():
    s = paper_bot.new_state(TODAY)
    assert all(b["cash"] == 500_000 for b in s["books"].values())


def test_iv_rank_uses_120_weeks():
    seen = []
    real = paper_bot.iv_rank
    with patch("paper_bot.iv_rank", side_effect=lambda cur, hist: seen.append(len(hist)) or real(cur, hist)), \
         patch("paper_bot.choose_contract", return_value=(None, "test stop")):
        _run(FakeData(), _state())
    assert seen and all(n == 120 for n in seen)


def test_ticker_cap_15pct():
    # account $500,000 -> cap $75,000: a $700 put ($70,000) fits, an $800 put ($80,000) does not
    for strike, fits in ((700.0, True), (800.0, False)):
        c = {"symbol": "X", "kind": "put", "strike": strike, "exp": (TODAY + timedelta(days=35)).isoformat(),
              "prem": 9.0, "delta": 0.2}
        state = _state()
        with patch("paper_bot.iv_rank", return_value=0.9), \
             patch("paper_bot.choose_contract", return_value=(c, "ok")):
            logs, notes = _run(FakeData(), state)
        sold = [a for a in logs if a[0] == "wheel_only" and a[1] == "SPY" and a[2].startswith("SELL PUT")]
        assert bool(sold) == fits, (strike, notes)


def _itm_call_case(time_value, ex_div_in_days, div=1.80):
    # QQQ at 600, short 580 call: intrinsic 20. Option mid = 20 + time_value.
    mid = 20.0 + time_value
    chain = [{"t": "QQQ", "kind": "call", "symbol": "QQQC", "strike": 580.0, "bid": mid - 0.05, "ask": mid + 0.05,
              "iv": 0.2}]
    ex = {"QQQ": (TODAY + timedelta(days=ex_div_in_days), div)} if ex_div_in_days is not None else {}
    state = _state()
    p = _call_position(state)
    with patch("paper_bot.choose_contract", return_value=(None, "test stop")):
        logs, notes = _run(FakeData(chain=chain, ex_div=ex), state)
    return state, p, logs, notes


def test_early_assignment_when_time_value_below_dividend():
    state, p, logs, notes = _itm_call_case(time_value=0.50, ex_div_in_days=1)
    b = state["books"]["wheel_only"]
    assert p["shares"] == 0 and p["opt"] is None
    assert any(a[2].startswith("CALLED AWAY EARLY") for a in logs)
    # option P/L: sold for 10.00, worth 20.00 intrinsic when assigned -> -1,000 less the $0.65 fee
    assert b["closed_pl"][-1] == -1000.65


def test_no_early_assignment_when_time_value_above_dividend():
    state, p, logs, _ = _itm_call_case(time_value=3.00, ex_div_in_days=1)
    assert p["shares"] == 100 and p["opt"] is not None
    assert not any(a[2].startswith("CALLED AWAY EARLY") for a in logs)


def test_no_early_assignment_when_ex_dividend_is_later():
    state, p, logs, _ = _itm_call_case(time_value=0.50, ex_div_in_days=6)
    assert p["shares"] == 100 and p["opt"] is not None


def test_friday_checks_monday_ex_dividend():
    global TODAY
    old = TODAY
    TODAY = date(2027, 1, 8)  # Friday; ex-dividend Monday Jan 11
    try:
        state, p, logs, _ = _itm_call_case(time_value=0.50, ex_div_in_days=3)
        assert p["shares"] == 0
    finally:
        TODAY = old


def test_unknown_ex_dividend_date_is_reported():
    state, p, logs, notes = _itm_call_case(time_value=0.50, ex_div_in_days=None)
    assert p["shares"] == 100
    assert any("no upcoming ex-dividend date" in n for n in notes)


def test_dividends_paid_on_shares_held():
    # wheel_only holds 100 QQQ; core_wheel holds 10 SPY core shares. QQQ pays $0.75 ex-today, SPY $1.80.
    state = _state()
    state["books"]["wheel_only"]["positions"]["QQQ"]["shares"] = 100
    state["books"]["core_wheel"]["core_shares"] = 10.0
    data = FakeData(divs={"QQQ": [(TODAY, 0.75)], "SPY": [(TODAY, 1.80)]})
    with patch("paper_bot.choose_contract", return_value=(None, "test stop")):
        logs, _ = _run(data, state)
    paid = {(a[0], a[1]): a[6] for a in logs if a[2].startswith("DIVIDEND")}
    assert paid[("wheel_only", "QQQ")] == 75.0
    assert paid[("core_wheel", "SPY")] == 18.0
    assert paid[("wheel_only", "SPY")] == 1.80  # _state() gives every book 1 placeholder core share
    assert state["bench_divs"] == 1.80


def test_no_dividend_for_ex_date_before_last_run():
    state = _state()
    state["books"]["wheel_only"]["positions"]["QQQ"]["shares"] = 100
    data = FakeData(divs={"QQQ": [(TODAY - timedelta(days=1), 0.75)]})  # ex-date = last run day: already counted
    with patch("paper_bot.choose_contract", return_value=(None, "test stop")):
        logs, _ = _run(data, state)
    assert not any(a[2].startswith("DIVIDEND") and a[1] == "QQQ" for a in logs)


def test_dividend_read_failure_is_reported():
    state = _state()
    data = FakeData(divs={"MSFT": None})
    with patch("paper_bot.choose_contract", return_value=(None, "test stop")):
        logs, notes = _run(data, state)
    assert any("MSFT: couldn't read dividends" in n for n in notes)


def test_benchmark_includes_dividends(tmp_path):
    state = _state()
    state["bench_divs"] = 5.0
    with patch("paper_bot.STATUS", str(tmp_path / "STATUS.md")):
        paper_bot.write_status(FakeData(), state, {"SPY": 650.0, "QQQ": 600.0, "AAPL": 300.0, "MSFT": 400.0},
                               TODAY, [], 650.0)
    text = (tmp_path / "STATUS.md").read_text()
    # $500,000 x (650 + 5) / 650 = $503,846, +0.77%
    assert "hold SPY (benchmark, with dividends) | $503,846 | +0.77%" in text
