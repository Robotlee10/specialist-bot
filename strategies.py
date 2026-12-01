"""Strategy logic — pure functions, no I/O, so tests can drive them directly.

Futures pump-follow (per DESIGN.md): enter on a >=entry_pct rise in 5 min
(capped at entry_cap_pct), SL -2%, max hold 30 min. Trailing coins arm at
+3% and trail 1.5% off the peak; 1000PEPE does NOT trail — fixed TP +3%.

Spot RSI(14) mean reversion: buy below 30 with the falling-knife guard on;
exit when RSI crosses the per-pair sell threshold AND the profit floor
(+0.40%) is met — the floor can block an exit, never force one.
"""


def pct_change(old: float, new: float) -> float:
    return (new / old - 1.0) * 100.0 if old else 0.0


# ---------------------------------------------------------------- futures
def futures_entry_signal(change_5m_pct: float, params: dict) -> bool:
    lo = float(params.get("entry_pct", 4.0))
    hi = float(params.get("entry_cap_pct", 5.0))
    return lo <= change_5m_pct <= hi


def futures_exit_reason(pos: dict, price: float, now: float, params: dict):
    """Return an exit reason ('SL'/'TRAIL'/'TP'/'TIME') or None to hold.

    `pos` is mutated: its peak price is updated with `price` first.
    """
    pos["peak_price"] = max(pos.get("peak_price", pos["entry_price"]), price)
    pnl = pct_change(pos["entry_price"], price)
    if pnl <= float(params.get("sl_pct", -2.0)):
        return "SL"
    if params.get("trailing", False):
        peak_gain = pct_change(pos["entry_price"], pos["peak_price"])
        if peak_gain >= float(params.get("trail_arm_pct", 3.0)):
            trail_line = pos["peak_price"] * (1 - float(params.get("trail_pct", 1.5)) / 100.0)
            if price <= trail_line:
                return "TRAIL"
    elif pnl >= float(params.get("tp_pct", 3.0)):
        return "TP"
    if now - pos["entry_time"] >= float(params.get("max_hold_min", 30)) * 60:
        return "TIME"
    return None


# ------------------------------------------------------------------- spot
def wilder_rsi(closes, period: int = 14):
    """Wilder RSI of the last close; None until enough data."""
    if len(closes) < period + 1:
        return None
    gains, losses = [], []
    for a, b in zip(closes, closes[1:]):
        d = b - a
        gains.append(max(d, 0.0))
        losses.append(max(-d, 0.0))
    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period
    for g, l in zip(gains[period:], losses[period:]):
        avg_gain = (avg_gain * (period - 1) + g) / period
        avg_loss = (avg_loss * (period - 1) + l) / period
    if avg_loss == 0:
        return 100.0
    rs = avg_gain / avg_loss
    return 100.0 - 100.0 / (1.0 + rs)


def spot_entry_signal(rsi, closes, params: dict) -> bool:
    if rsi is None or rsi >= float(params.get("buy_rsi_below", 30)):
        return False
    if params.get("falling_knife_guard", True) and len(closes) >= 2:
        # Guard: don't catch a knife still in freefall on the last candle.
        if pct_change(closes[-2], closes[-1]) < float(params.get("guard_max_drop_pct", -1.0)):
            return False
    return True


def spot_exit_reason(rsi, pnl_pct: float, params: dict):
    """'RSI' when RSI is above the per-pair threshold AND the profit floor
    (+0.40% by default) is met; otherwise None (floor blocks the exit)."""
    if rsi is None or rsi <= float(params.get("sell_rsi_above", 55)):
        return None
    if pnl_pct < float(params.get("profit_floor_pct", 0.40)):
        return None
    return "RSI"
