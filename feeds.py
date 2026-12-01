"""Public market data only — Binance public REST, no API keys, read-only.
Returns plain close-price lists so strategies stay testable offline.
"""
import json
import urllib.request

FUTURES_BASE = "https://fapi.binance.com/fapi/v1/klines"
SPOT_BASE = "https://api.binance.com/api/v3/klines"


def fetch_closes(base_url: str, feed_symbol: str, interval="5m", limit=60):
    url = f"{base_url}?symbol={feed_symbol}&interval={interval}&limit={limit}"
    req = urllib.request.Request(url, headers={"User-Agent": "specialist-bot/1.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        rows = json.loads(resp.read())
    return [float(r[4]) for r in rows]  # close prices, oldest first


def futures_closes(feed_symbol: str, limit=60):
    return fetch_closes(FUTURES_BASE, feed_symbol, limit=limit)


def spot_closes(feed_symbol: str, limit=60):
    return fetch_closes(SPOT_BASE, feed_symbol, limit=limit)
