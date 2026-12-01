"""Universe loading + blacklist enforcement.

The blacklists below are HARD-CODED and checked before any strategy logic.
universe.json can add symbols to a blacklist, but it can never remove one
from these sets — a mis-edited config cannot un-blacklist a known loser.
"""
import json
from pathlib import Path

HARD_BLACKLIST = {
    "futures": {"BULLA", "ZEC", "COMP", "ARIA", "ICNT", "GWEI", "AKE"},
    "spot": {"XAUT", "ZEC", "BTC", "LTC", "BNB", "USDC"},
}


def base_symbol(name: str) -> str:
    """'TIAUSDT' / 'tia' -> 'TIA' (base asset, upper-case)."""
    s = str(name).upper().strip()
    return s[:-4] if s.endswith("USDT") and len(s) > 4 else s


def is_blacklisted(module: str, symbol: str) -> bool:
    return base_symbol(symbol) in HARD_BLACKLIST[module]


class Universe:
    def __init__(self, raw: dict):
        self.raw = raw
        self.risk = raw.get("risk", {})
        self.warnings = []
        self.modules = {}
        for module in ("futures", "spot"):
            cfg = raw.get(module, {})
            blacklist = HARD_BLACKLIST[module] | {
                base_symbol(s) for s in cfg.get("blacklist", [])
            }
            defaults = cfg.get("defaults", {})
            trade, watch = [], []
            for entry in cfg.get("trade", []):
                sym = base_symbol(entry["symbol"])
                if sym in blacklist:
                    self.warnings.append(
                        f"{module}: {sym} is blacklisted — removed from trade list")
                    continue
                trade.append({**defaults, **entry, "symbol": sym})
            for entry in cfg.get("watch", []):
                sym = base_symbol(entry["symbol"])
                if sym in blacklist:
                    self.warnings.append(
                        f"{module}: {sym} is blacklisted — removed from watch list")
                    continue
                watch.append({**defaults, **entry, "symbol": sym})
            self.modules[module] = {
                "quote": cfg.get("quote", "USDT"),
                "blacklist": blacklist,
                "trade": trade,
                "watch": watch,
            }

    def trade_params(self, module: str, symbol: str):
        """Per-coin params if symbol is on the trade list, else None."""
        sym = base_symbol(symbol)
        if is_blacklisted(module, sym):
            return None
        for entry in self.modules[module]["trade"]:
            if entry["symbol"] == sym:
                return entry
        return None

    def tradable_symbols(self, module: str):
        return [e["symbol"] for e in self.modules[module]["trade"]]

    def watched_symbols(self, module: str):
        m = self.modules[module]
        return [e["symbol"] for e in m["trade"]] + [e["symbol"] for e in m["watch"]]

    def feed_symbol(self, module: str, symbol: str) -> str:
        return base_symbol(symbol) + self.modules[module]["quote"]


def load_universe(path) -> Universe:
    return Universe(json.loads(Path(path).read_text()))
