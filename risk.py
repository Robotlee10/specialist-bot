"""Shared risk manager: daily caps + repeat-loser guardrail, persisted to disk.

State file (JSON) holds: today's date, trades opened today per module,
realised PnL today, recent stop-out timestamps per symbol, and guardrail
blocks (symbol -> blocked-until epoch). It is rewritten on every change,
so the guardrail survives a restart.
"""
import json
import time
from pathlib import Path


class RiskManager:
    def __init__(self, risk_cfg: dict, state_path):
        self.cfg = risk_cfg or {}
        self.path = Path(state_path)
        self.max_concurrent = int(self.cfg.get("max_concurrent_positions", 6))
        self.daily_caps = self.cfg.get("daily_trade_cap_per_module", {})
        self.daily_loss_cap = float(self.cfg.get("daily_loss_cap_usdt", 20.0))
        g = self.cfg.get("guardrail", {})
        self.sl_limit = int(g.get("sl_limit", 2))
        self.window_s = float(g.get("window_hours", 24)) * 3600
        self.block_s = float(g.get("block_hours", 24)) * 3600
        self.state = self._load()

    # -- persistence -----------------------------------------------------
    def _load(self):
        if self.path.exists():
            try:
                return json.loads(self.path.read_text())
            except (ValueError, OSError):
                pass
        return {"date": "", "opened": {}, "pnl_usdt": 0.0,
                "stop_outs": {}, "blocked_until": {}}

    def _save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.state, indent=1))

    # -- daily rollover --------------------------------------------------
    def _roll(self, now: float):
        day = time.strftime("%Y-%m-%d", time.gmtime(now))
        if self.state.get("date") != day:
            self.state.update({"date": day, "opened": {}, "pnl_usdt": 0.0})
            self._save()

    # -- checks ----------------------------------------------------------
    def is_blocked(self, symbol: str, now: float = None) -> bool:
        now = time.time() if now is None else now
        return self.state.get("blocked_until", {}).get(symbol, 0) > now

    def can_open(self, module: str, symbol: str, open_count: int,
                 now: float = None):
        """Return (allowed, reason). Checked before every paper entry."""
        now = time.time() if now is None else now
        self._roll(now)
        if self.is_blocked(symbol, now):
            return False, f"guardrail: {symbol} blocked after repeat stop-outs"
        if open_count >= self.max_concurrent:
            return False, "max concurrent positions reached"
        cap = int(self.daily_caps.get(module, 9999))
        if self.state["opened"].get(module, 0) >= cap:
            return False, f"daily trade cap reached for {module}"
        if self.state["pnl_usdt"] <= -abs(self.daily_loss_cap):
            return False, "daily loss cap reached — no new entries today"
        return True, "ok"

    # -- recording -------------------------------------------------------
    def record_open(self, module: str, now: float = None):
        now = time.time() if now is None else now
        self._roll(now)
        self.state["opened"][module] = self.state["opened"].get(module, 0) + 1
        self._save()

    def record_exit(self, module: str, symbol: str, exit_reason: str,
                    pnl_usdt: float, now: float = None):
        now = time.time() if now is None else now
        self._roll(now)
        self.state["pnl_usdt"] = round(self.state["pnl_usdt"] + pnl_usdt, 6)
        if exit_reason == "SL":
            recent = [t for t in self.state["stop_outs"].get(symbol, [])
                      if now - t < self.window_s]
            recent.append(now)
            self.state["stop_outs"][symbol] = recent
            if len(recent) >= self.sl_limit:
                self.state["blocked_until"][symbol] = now + self.block_s
        self._save()
