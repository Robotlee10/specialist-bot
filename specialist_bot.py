"""Specialist Bot v1 — PAPER ONLY.

One process, one poll loop, ~13 traded symbols. There is deliberately NO
live-order code in this project: entries/exits are recorded prices in a
journal, nothing is ever sent to an exchange account. If DRY_RUN is set to
anything but true the bot refuses to start, as a tripwire.

Usage:
    python3 specialist_bot.py --once            # one poll cycle (paper, public data)
    python3 specialist_bot.py                   # loop every POLL_SECONDS (default 60)
    python3 specialist_bot.py --no-network      # loop skeleton with feeds disabled (tests)

Module switches via env: FUTURES_MODE=PAPER|OFF, SPOT_MODE=PAPER|OFF.
Telegram via env: TELEGRAM_BOT_TOKEN + TELEGRAM_CHAT_ID (optional).
"""
import argparse
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from config import load_universe            # noqa: E402
from engine import PaperEngine               # noqa: E402
from risk import RiskManager                 # noqa: E402
from telegram_stub import Telegram           # noqa: E402
import strategies                            # noqa: E402

ROOT = Path(__file__).parent


def module_enabled(name: str) -> bool:
    return os.environ.get(f"{name}_MODE", "PAPER").upper() != "OFF"


def poll_futures(uni, engine, tg, closes_fn, now=None):
    now = time.time() if now is None else now
    for sym in uni.tradable_symbols("futures"):
        params = uni.trade_params("futures", sym)
        pos = engine.get("futures", sym)
        try:
            closes = closes_fn(uni.feed_symbol("futures", sym))
        except Exception as exc:  # public feed hiccup — skip this symbol
            print(f"futures {sym}: feed error {exc}")
            continue
        if not closes:
            continue
        price = closes[-1]
        if pos is not None:
            reason = strategies.futures_exit_reason(pos, price, now, params)
            if reason:
                row = engine.close_position("futures", sym, price, reason, now)
                tg.send(f"PAPER futures exit {sym} {reason} {row['pnl_pct']:+.2f}%")
            else:
                engine.save()  # persist updated peak
        elif len(closes) >= 2:
            change = strategies.pct_change(closes[-2], price)
            if strategies.futures_entry_signal(change, params):
                if engine.open_position("futures", sym, price, now):
                    tg.send(f"PAPER futures entry {sym} @ {price} (+{change:.2f}%/5m)")
    # watch-only: log signals, never trade
    for entry in uni.modules["futures"]["watch"]:
        sym = entry["symbol"]
        try:
            closes = closes_fn(uni.feed_symbol("futures", sym))
        except Exception:
            continue
        if len(closes) >= 2:
            change = strategies.pct_change(closes[-2], closes[-1])
            if change >= float(entry.get("entry_pct", 3.0)):
                print(f"WATCH futures {sym}: +{change:.2f}%/5m signal (log only)")


def poll_spot(uni, engine, tg, closes_fn, now=None):
    now = time.time() if now is None else now
    for sym in uni.tradable_symbols("spot"):
        params = uni.trade_params("spot", sym)
        pos = engine.get("spot", sym)
        try:
            closes = closes_fn(uni.feed_symbol("spot", sym))
        except Exception as exc:
            print(f"spot {sym}: feed error {exc}")
            continue
        if len(closes) < 20:
            continue
        rsi = strategies.wilder_rsi(closes, int(params.get("rsi_period", 14)))
        price = closes[-1]
        if pos is not None:
            pnl = strategies.pct_change(pos["entry_price"], price)
            reason = strategies.spot_exit_reason(rsi, pnl, params)
            if reason:
                row = engine.close_position("spot", sym, price, reason, now)
                tg.send(f"PAPER spot exit {sym} {reason} {row['pnl_pct']:+.2f}%")
        elif strategies.spot_entry_signal(rsi, closes, params):
            if engine.open_position("spot", sym, price, now):
                tg.send(f"PAPER spot entry {sym} @ {price} (RSI {rsi:.1f})")
    for entry in uni.modules["spot"]["watch"]:
        sym = entry["symbol"]
        try:
            closes = closes_fn(uni.feed_symbol("spot", sym))
        except Exception:
            continue
        if len(closes) >= 20:
            rsi = strategies.wilder_rsi(closes, int(entry.get("rsi_period", 14)))
            if rsi is not None and rsi < float(entry.get("buy_rsi_below", 30)):
                print(f"WATCH spot {sym}: RSI {rsi:.1f} signal (log only)")


def main():
    ap = argparse.ArgumentParser(description="Specialist Bot v1 (paper only)")
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--no-network", action="store_true",
                    help="skip feed calls (loop skeleton / smoke)")
    ap.add_argument("--universe", default=str(ROOT / "universe.json"))
    ap.add_argument("--state-dir", default=str(ROOT / "state"))
    ap.add_argument("--poll-seconds", type=int,
                    default=int(os.environ.get("POLL_SECONDS", "60")))
    a = ap.parse_args()

    if os.environ.get("DRY_RUN", "true").lower() != "true":
        print("REFUSING TO START: Specialist Bot v1 is paper-only; DRY_RUN must be true.")
        return 2

    uni = load_universe(a.universe)
    for w in uni.warnings:
        print(f"universe warning: {w}")
    risk = RiskManager(uni.risk, Path(a.state_dir) / "risk_state.json")
    engine = PaperEngine(uni, risk, a.state_dir)
    tg = Telegram(os.environ.get("TELEGRAM_BOT_TOKEN", ""),
                  os.environ.get("TELEGRAM_CHAT_ID", ""))
    print(f"Specialist Bot v1 PAPER — futures trades: {uni.tradable_symbols('futures')}, "
          f"spot trades: {uni.tradable_symbols('spot')}")

    if a.no_network:
        print("no-network mode: feeds disabled, nothing to poll.")
        return 0

    import feeds
    while True:
        if module_enabled("FUTURES"):
            poll_futures(uni, engine, tg, feeds.futures_closes)
        if module_enabled("SPOT"):
            poll_spot(uni, engine, tg, feeds.spot_closes)
        if a.once:
            return 0
        time.sleep(a.poll_seconds)


if __name__ == "__main__":
    sys.exit(main())
