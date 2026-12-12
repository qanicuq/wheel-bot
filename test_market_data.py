"""Checks for market_data.py (FMP + tastytrade first, Yahoo backup; Dec 2026), with fake replies instead of the web.
Run: python -m pytest -q test_market_data.py"""
from datetime import date, datetime, timedelta
from unittest.mock import patch

import market_data as md
import paper_bot

TODAY = date(2027, 1, 6)  # a Wednesday
NY_NOON = datetime(2027, 1, 6, 12, 0, tzinfo=md.NY).timestamp()


class Resp:
    def __init__(self, body, status=200):
        self.body, self.status_code = body, status

    def json(self):
        return self.body


def fake_get(replies, seen=None):
    """replies: {path ending: body}. Records (path, params, headers)."""
    def get(url, params=None, headers=None, timeout=0):
        if seen is not None:
            seen.append((url, params, headers))
        for end, body in replies.items():
            if url.endswith(end):
                return body if isinstance(body, Resp) else Resp(body)
        return Resp([], 404)
    return get


def eod(days, close=100.0, newest=TODAY - timedelta(days=1)):
    return [{"date": str(newest - timedelta(days=i)), "close": close + i} for i in range(days)]


def test_daily_closes_adds_todays_live_price(monkeypatch):
    monkeypatch.setenv("FMP_API_KEY", "K")
    seen = []
    replies = {"historical-price-eod/full": eod(5), "quote": [{"price": 99.5, "timestamp": NY_NOON}]}
    with patch.object(md.requests, "get", fake_get(replies, seen)):
        h = md.daily_closes("SPY", TODAY)
    assert h[0][0] < h[-1][0] and h[-1] == (TODAY, 99.5) and h[-2] == (TODAY - timedelta(days=1), 100.0)
    assert all(hdr == {"apikey": "K"} and "K" not in url for url, _, hdr in seen)  # key only in the header


def test_daily_closes_no_today_bar_on_a_holiday(monkeypatch):
    monkeypatch.setenv("FMP_API_KEY", "K")
    yesterday_close = datetime(2027, 1, 5, 16, 0, tzinfo=md.NY).timestamp()
    replies = {"historical-price-eod/full": eod(5), "quote": [{"price": 99.5, "timestamp": yesterday_close}]}
    with patch.object(md.requests, "get", fake_get(replies)):
        h = md.daily_closes("SPY", TODAY)
    assert h[-1][0] == TODAY - timedelta(days=1)  # so paper_bot.main says the market is closed today


def test_daily_closes_stale_or_missing_gives_none(monkeypatch):
    monkeypatch.setenv("FMP_API_KEY", "K")
    with patch.object(md.requests, "get", fake_get({"historical-price-eod/full": eod(5, newest=TODAY - timedelta(days=10))})):
        assert md.daily_closes("SPY", TODAY) is None
    with patch.object(md.requests, "get", fake_get({"historical-price-eod/full": Resp("limit", 429)})):
        assert md.daily_closes("SPY", TODAY) is None
    monkeypatch.delenv("FMP_API_KEY")
    assert md.daily_closes("SPY", TODAY) is None


def test_next_earnings_and_dividends(monkeypatch):
    monkeypatch.setenv("FMP_API_KEY", "K")
    replies = {"earnings": [{"date": "2027-04-30"}, {"date": "2027-01-28"}, {"date": "2026-10-30"}],
               "dividends": [{"date": "2027-02-18", "adjDividend": 0.98}, {"date": "2026-11-19", "adjDividend": 0.91}]}
    with patch.object(md.requests, "get", fake_get(replies)):
        assert md.next_earnings("MSFT", TODAY) == date(2027, 1, 28)
        data = paper_bot.MarketData.__new__(paper_bot.MarketData)
        data._today, data._fmp_hist, data._divs = TODAY, {}, {}
        assert data.dividends_between("MSFT", date(2026, 11, 1), date(2026, 11, 30)) == 0.91
        assert data.dividends_between("MSFT", date(2026, 12, 1), TODAY) == 0.0
        assert data.next_ex_dividend("MSFT", TODAY) == (date(2027, 2, 18), 0.98)


def test_chain_from_tastytrade(monkeypatch):
    for k in ("TT_CLIENT_ID", "TT_CLIENT_SECRET", "TT_REFRESH_TOKEN"):
        monkeypatch.setenv(k, "x")
    md._cache.clear()
    nested = {"data": {"items": [{"root-symbol": "AAPL", "expirations": [{"expiration-date": "2027-02-12", "strikes": [
        {"strike-price": "290.0", "call": "AAPL  270212C00290000", "put": "AAPL  270212P00290000"},
        {"strike-price": "280.0", "call": "AAPL  270212C00280000", "put": "AAPL  270212P00280000"}]}]}]}}
    quotes = {"data": {"items": [
        {"symbol": "AAPL  270212P00290000", "bid": "9.1", "ask": "9.4", "volatility": "0.25"},
        {"symbol": "AAPL  270212P00280000", "bid": "5.0", "ask": "5.3", "volatility": "0.27"}]}}
    seen = []
    with patch.object(md.requests, "post", lambda *a, **k: Resp({"access_token": "tok"})), \
            patch.object(md.requests, "get", fake_get({"/nested": nested, "/market-data/by-type": quotes}, seen)):
        assert md.expirations("AAPL") == [date(2027, 2, 12)]
        ch = md.chain("AAPL", date(2027, 2, 12), "put")
    assert ch == [{"symbol": "AAPL270212P00280000", "strike": 280.0, "bid": 5.0, "ask": 5.3, "iv": 0.27},
                  {"symbol": "AAPL270212P00290000", "strike": 290.0, "bid": 9.1, "ask": 9.4, "iv": 0.25}]
    query = seen[-1][1]
    assert query.startswith("equity-option=") and "," in query and "%2C" not in query  # commas unencoded


def test_market_data_falls_back_to_yahoo_per_item(monkeypatch):
    monkeypatch.delenv("FMP_API_KEY", raising=False)
    for k in ("TT_CLIENT_ID", "TT_CLIENT_SECRET", "TT_REFRESH_TOKEN"):
        monkeypatch.delenv(k, raising=False)
    md._cache.clear()
    data = paper_bot.MarketData.__new__(paper_bot.MarketData)
    data._today, data._fmp_hist, data._divs = TODAY, {}, {}
    y = paper_bot.YahooData
    with patch.object(y, "history", lambda s, t: [("yahoo", 1.0)]), \
            patch.object(y, "expirations", lambda s, t: ["yahoo"]), \
            patch.object(y, "chain", lambda s, t, e, k: ["yahoo"]), \
            patch.object(y, "next_earnings", lambda s, t: "yahoo"), \
            patch.object(y, "dividends_between", lambda s, t, a, b: "yahoo"), \
            patch.object(y, "next_ex_dividend", lambda s, t, d: "yahoo"):
        assert data.history("SPY") == [("yahoo", 1.0)]
        assert data.expirations("SPY") == ["yahoo"] and data.chain("SPY", TODAY, "put") == ["yahoo"]
        assert data.next_earnings("SPY") == "yahoo"
        assert data.dividends_between("SPY", TODAY, TODAY) == "yahoo" and data.next_ex_dividend("SPY", TODAY) == "yahoo"
