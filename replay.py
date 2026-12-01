"""Offline replay of the futures pump module over local Binance 5m zips
(~/workspace/futures-move-research/data/<SYMBOL>-5m-*.zip).

Intra-candle model, approximating the live bot's 1-minute polling: an entry
triggers when a candle's HIGH reaches +entry_pct vs the previous close, and
fills at that trigger price (which is by construction within the entry cap).
Exits on later candles use high/low: peak from highs, SL/TRAIL/TP fill at
their lines when the low/high crosses them, TIME fills at the close after
max_hold. 4h per-symbol cooldown after an exit. Watch-only and blacklisted
symbols are never traded. Journal CSV matches the live paper journal shape.
"""
import csv
import io
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from config import base_symbol, is_blacklisted, load_universe  # noqa: E402
from engine import JOURNAL_FIELDS  # noqa: E402
from strategies import pct_change  # noqa: E402

CANDLE_MS = 5 * 60 * 1000


def load_candles(data_dir: Path, feed_symbol: str):
    """Return [(open_time_ms, high, low, close), ...] sorted by time."""
    rows = {}
    for zpath in sorted(data_dir.glob(f"{feed_symbol}-5m-*.zip")):
        with zipfile.ZipFile(zpath) as z:
            for name in z.namelist():
                if not name.endswith(".csv"):
                    continue
                text = z.read(name).decode()
                for row in csv.reader(io.StringIO(text)):
                    try:
                        t = int(row[0])
                        rows[t] = (float(row[2]), float(row[3]), float(row[4]))
                    except (ValueError, IndexError):
                        continue  # header row
    return [(t, *ohlc) for t, ohlc in sorted(rows.items())]


def _intrabar_exit(pos, high, low, close, now, params):
    """Exit (reason, fill_price) for one candle after the entry candle."""
    entry = pos["entry_price"]
    pos["peak_price"] = max(pos["peak_price"], high)
    sl_line = entry * (1 + float(params.get("sl_pct", -2.0)) / 100.0)
    if low <= sl_line:
        return "SL", sl_line
    if params.get("trailing", False):
        peak_gain = pct_change(entry, pos["peak_price"])
        if peak_gain >= float(params.get("trail_arm_pct", 3.0)):
            trail_line = pos["peak_price"] * (1 - float(params.get("trail_pct", 1.5)) / 100.0)
            if low <= trail_line:
                return "TRAIL", trail_line
    else:
        tp_line = entry * (1 + float(params.get("tp_pct", 3.0)) / 100.0)
        if high >= tp_line:
            return "TP", tp_line
    if now - pos["entry_time"] >= float(params.get("max_hold_min", 30)) * 60:
        return "TIME", close
    return None


def replay_symbol(candles, params, notional=100.0):
    """Simulate one symbol; return list of closed-trade dicts."""
    trades, pos, cooldown_until = [], None, 0
    prev_close = None
    for t_ms, high, low, close in candles:
        now = t_ms / 1000.0
        if pos is not None:
            hit = _intrabar_exit(pos, high, low, close, now, params)
            if hit:
                reason, fill = hit
                pnl = pct_change(pos["entry_price"], fill)
                trades.append({
                    "module": "futures", "symbol": params["symbol"],
                    "entry_time": int(pos["entry_time"]), "exit_time": int(now),
                    "entry_price": round(pos["entry_price"], 10),
                    "exit_price": round(fill, 10),
                    "pnl_pct": round(pnl, 4),
                    "pnl_usdt": round(pnl / 100.0 * notional, 6),
                    "exit_reason": reason})
                pos = None
                cooldown_until = now + float(params.get("cooldown_hours", 4)) * 3600
        elif prev_close is not None and now >= cooldown_until:
            trigger = prev_close * (1 + float(params.get("entry_pct", 4.0)) / 100.0)
            cap = prev_close * (1 + float(params.get("entry_cap_pct", 5.0)) / 100.0)
            if high >= trigger and trigger <= cap:
                pos = {"entry_price": trigger, "entry_time": now,
                       "peak_price": trigger}
        prev_close = close
    return trades


def run_replay(universe_path, data_dir, out_csv, symbols=None):
    uni = load_universe(universe_path)
    data_dir = Path(data_dir)
    notional = float(uni.risk.get("notional_usdt", {}).get("futures", 100.0))
    targets = symbols or uni.tradable_symbols("futures")
    all_trades, signals = [], {}
    for sym in targets:
        base = base_symbol(sym)
        if is_blacklisted("futures", base):
            continue
        params = uni.trade_params("futures", base)
        if params is None:
            continue
        candles = load_candles(data_dir, uni.feed_symbol("futures", base))
        if len(candles) < 2:
            continue
        trades = replay_symbol(candles, params, notional)
        signals[base] = len(trades)
        all_trades.extend(trades)
    all_trades.sort(key=lambda r: r["exit_time"])
    out_csv = Path(out_csv)
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with out_csv.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=JOURNAL_FIELDS)
        w.writeheader()
        w.writerows(all_trades)
    return all_trades


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Specialist Bot futures replay (offline)")
    ap.add_argument("--data-dir", default=str(
        Path(__file__).parent.parent / "futures-move-research" / "data"))
    ap.add_argument("--universe", default=str(Path(__file__).parent / "universe.json"))
    ap.add_argument("--out", default=str(Path(__file__).parent / "state" / "replay_journal.csv"))
    ap.add_argument("--symbols", nargs="*", help="base symbols, default = futures trade list")
    a = ap.parse_args()
    trades = run_replay(a.universe, a.data_dir, a.out, a.symbols)
    total = sum(t["pnl_pct"] for t in trades)
    wins = sum(1 for t in trades if t["pnl_pct"] > 0)
    print(f"replay: {len(trades)} closed trades, {wins} wins, "
          f"sum pnl {total:+.2f}% -> {a.out}")
    for t in trades[:50]:
        print(f"  {t['symbol']:9s} {t['exit_reason']:6s} {t['pnl_pct']:+.2f}%")
