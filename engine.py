"""Paper engine: positions, journal, persistence. PAPER ONLY — this module
has no order-placement code at all; an 'entry' is just a recorded price.

Blacklist enforcement lives here too (defence in depth): open_position
refuses blacklisted symbols even if the caller bypassed the config loader.
"""
import csv
import json
import time
from pathlib import Path

from config import base_symbol, is_blacklisted
from strategies import pct_change

JOURNAL_FIELDS = ["module", "symbol", "entry_time", "exit_time", "entry_price",
                  "exit_price", "pnl_pct", "pnl_usdt", "exit_reason"]


class PaperEngine:
    def __init__(self, universe, risk, state_dir):
        self.universe = universe
        self.risk = risk
        self.dir = Path(state_dir)
        self.dir.mkdir(parents=True, exist_ok=True)
        self.positions_path = self.dir / "positions.json"
        self.journal_path = self.dir / "journal.csv"
        self.positions = self._load_positions()
        self.notional = universe.risk.get("notional_usdt", {})

    # -- persistence -----------------------------------------------------
    def _load_positions(self):
        if self.positions_path.exists():
            try:
                return json.loads(self.positions_path.read_text())
            except (ValueError, OSError):
                return {}
        return {}

    def _save_positions(self):
        self.positions_path.write_text(json.dumps(self.positions, indent=1))

    def _journal(self, row):
        new = not self.journal_path.exists()
        with self.journal_path.open("a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=JOURNAL_FIELDS)
            if new:
                w.writeheader()
            w.writerow(row)

    # -- trading (paper) ---------------------------------------------------
    @staticmethod
    def _key(module, symbol):
        return f"{module}:{symbol}"

    def open_position(self, module, symbol, price, now=None):
        """Open a paper long. Returns the position dict, or None if refused
        (blacklist, duplicate, or risk manager said no)."""
        now = time.time() if now is None else now
        sym = base_symbol(symbol)
        if is_blacklisted(module, sym):
            return None
        params = self.universe.trade_params(module, sym)
        if params is None:  # not on the trade list (watch-only or unknown)
            return None
        key = self._key(module, sym)
        if key in self.positions:
            return None
        ok, _reason = self.risk.can_open(module, sym, len(self.positions), now)
        if not ok:
            return None
        pos = {"module": module, "symbol": sym, "entry_price": float(price),
               "entry_time": now, "peak_price": float(price)}
        self.positions[key] = pos
        self.risk.record_open(module, now)
        self._save_positions()
        return pos

    def close_position(self, module, symbol, price, reason, now=None):
        now = time.time() if now is None else now
        key = self._key(module, base_symbol(symbol))
        pos = self.positions.pop(key, None)
        if pos is None:
            return None
        pnl_pct = pct_change(pos["entry_price"], price)
        notional = float(self.notional.get(module, 100.0))
        pnl_usdt = round(pnl_pct / 100.0 * notional, 6)
        row = {"module": module, "symbol": pos["symbol"],
               "entry_time": int(pos["entry_time"]), "exit_time": int(now),
               "entry_price": pos["entry_price"], "exit_price": float(price),
               "pnl_pct": round(pnl_pct, 4), "pnl_usdt": pnl_usdt,
               "exit_reason": reason}
        self._journal(row)
        self.risk.record_exit(module, pos["symbol"], reason, pnl_usdt, now)
        self._save_positions()
        return row

    def get(self, module, symbol):
        return self.positions.get(self._key(module, base_symbol(symbol)))

    def save(self):
        self._save_positions()
