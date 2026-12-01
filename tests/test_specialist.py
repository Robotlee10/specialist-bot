"""v1 acceptance tests (DESIGN.md 'Tests v1 must pass') + unit tests.
Run:  python3 -m unittest discover -s tests -v   (from specialist-bot/)
"""
import json
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from config import is_blacklisted, load_universe          # noqa: E402
from engine import PaperEngine                            # noqa: E402
from risk import RiskManager                              # noqa: E402
import strategies                                         # noqa: E402

UNIVERSE = ROOT / "universe.json"
DATA_DIR = ROOT.parent / "futures-move-research" / "data"


def make_engine(tmp, universe_path=UNIVERSE):
    uni = load_universe(universe_path)
    risk = RiskManager(uni.risk, Path(tmp) / "risk_state.json")
    return uni, risk, PaperEngine(uni, risk, tmp)


class BlacklistTests(unittest.TestCase):
    def test_hard_blacklist_sets(self):
        for sym in ("BULLA", "ZEC", "COMP", "ARIA", "ICNT", "GWEI", "AKE"):
            self.assertTrue(is_blacklisted("futures", sym), sym)
            self.assertTrue(is_blacklisted("futures", sym + "USDT"), sym)
        for sym in ("XAUT", "ZEC", "BTC", "LTC", "BNB", "USDC"):
            self.assertTrue(is_blacklisted("spot", sym), sym)

    def test_blacklisted_cannot_open_even_if_misconfigured(self):
        with tempfile.TemporaryDirectory() as tmp:
            raw = json.loads(UNIVERSE.read_text())
            raw["futures"]["trade"].append({"symbol": "BULLA"})
            raw["futures"]["trade"].append({"symbol": "ZEC"})
            raw["spot"]["trade"].append({"symbol": "BTC"})
            raw["spot"]["trade"].append({"symbol": "XAUT"})
            # even deleting the json blacklist must not help: hard-coded wins
            raw["futures"]["blacklist"] = []
            raw["spot"]["blacklist"] = []
            bad = Path(tmp) / "bad_universe.json"
            bad.write_text(json.dumps(raw))
            uni, risk, engine = make_engine(tmp, bad)
            self.assertNotIn("BULLA", uni.tradable_symbols("futures"))
            self.assertNotIn("BTC", uni.tradable_symbols("spot"))
            now = time.time()
            for module, sym in (("futures", "BULLA"), ("futures", "ZEC"),
                                ("spot", "BTC"), ("spot", "XAUT")):
                self.assertIsNone(engine.open_position(module, sym, 100.0, now),
                                  f"{module} {sym} opened!")
            self.assertEqual(engine.positions, {})

    def test_watch_only_cannot_open(self):
        with tempfile.TemporaryDirectory() as tmp:
            _uni, _risk, engine = make_engine(tmp)
            now = time.time()
            self.assertIsNone(engine.open_position("futures", "AXS", 100.0, now))
            self.assertIsNone(engine.open_position("spot", "ETH", 100.0, now))
            self.assertIsNone(engine.open_position("spot", "HYPE", 100.0, now))


class FuturesExitTests(unittest.TestCase):
    def setUp(self):
        self.uni = load_universe(UNIVERSE)
        self.t0 = 1_700_000_000.0

    def test_pepe_fixed_tp_never_trails(self):
        p = self.uni.trade_params("futures", "1000PEPE")
        self.assertFalse(p["trailing"])
        pos = {"entry_price": 100.0, "entry_time": self.t0, "peak_price": 100.0}
        # +2.9%: no exit yet
        self.assertIsNone(strategies.futures_exit_reason(pos, 102.9, self.t0 + 60, p))
        # +3.1%: fixed TP fires (a trailing coin would have held here)
        self.assertEqual(
            strategies.futures_exit_reason(pos, 103.1, self.t0 + 120, p), "TP")

    def test_tia_trails(self):
        p = self.uni.trade_params("futures", "TIA")
        self.assertTrue(p["trailing"])
        pos = {"entry_price": 100.0, "entry_time": self.t0, "peak_price": 100.0}
        # run to +4% (past the +3% arm): no TP exit for a trailing coin
        self.assertIsNone(strategies.futures_exit_reason(pos, 104.0, self.t0 + 60, p))
        # small pullback, still above trail line (104 * 0.985 = 102.44): hold
        self.assertIsNone(strategies.futures_exit_reason(pos, 102.6, self.t0 + 120, p))
        # drop through the trail line: TRAIL exit
        self.assertEqual(
            strategies.futures_exit_reason(pos, 102.3, self.t0 + 180, p), "TRAIL")

    def test_sl_and_time_and_entry_window(self):
        p = self.uni.trade_params("futures", "SAND")
        pos = {"entry_price": 100.0, "entry_time": self.t0, "peak_price": 100.0}
        self.assertEqual(
            strategies.futures_exit_reason(pos, 97.9, self.t0 + 60, p), "SL")
        pos2 = {"entry_price": 100.0, "entry_time": self.t0, "peak_price": 100.0}
        self.assertEqual(strategies.futures_exit_reason(
            pos2, 100.5, self.t0 + 31 * 60, p), "TIME")
        self.assertFalse(strategies.futures_entry_signal(3.9, p))
        self.assertTrue(strategies.futures_entry_signal(4.5, p))
        self.assertFalse(strategies.futures_entry_signal(5.5, p))  # entry cap


class SpotRsiTests(unittest.TestCase):
    def setUp(self):
        self.uni = load_universe(UNIVERSE)

    def test_per_pair_sell_thresholds(self):
        bch = self.uni.trade_params("spot", "BCH")
        shib = self.uni.trade_params("spot", "SHIB")
        avax = self.uni.trade_params("spot", "AVAX")
        self.assertEqual(bch["sell_rsi_above"], 60)
        self.assertEqual(avax["sell_rsi_above"], 60)
        self.assertEqual(shib["sell_rsi_above"], 55)
        # RSI 58 with plenty of profit: SHIB exits, BCH holds
        self.assertEqual(strategies.spot_exit_reason(58, 2.0, shib), "RSI")
        self.assertIsNone(strategies.spot_exit_reason(58, 2.0, bch))
        self.assertEqual(strategies.spot_exit_reason(61, 2.0, bch), "RSI")

    def test_profit_floor_blocks_exit(self):
        shib = self.uni.trade_params("spot", "SHIB")
        # RSI way past threshold but only +0.20% profit: floor blocks
        self.assertIsNone(strategies.spot_exit_reason(75, 0.20, shib))
        # +0.50% clears the 0.40% floor
        self.assertEqual(strategies.spot_exit_reason(75, 0.50, shib), "RSI")

    def test_rsi_and_entry_guard(self):
        closes = [100 - i * 0.5 for i in range(30)]  # steady decline
        rsi = strategies.wilder_rsi(closes)
        self.assertIsNotNone(rsi)
        self.assertLess(rsi, 30)
        sol = self.uni.trade_params("spot", "SOL")
        # last candle dropped 0.5% — inside the guard's -1% limit: entry ok
        self.assertTrue(strategies.spot_entry_signal(rsi, closes, sol))
        crashing = closes[:-1] + [closes[-1] * 0.98]  # -2% last candle
        self.assertFalse(strategies.spot_entry_signal(rsi, crashing, sol))


class GuardrailTests(unittest.TestCase):
    def test_two_stop_outs_block_and_persist_across_restart(self):
        with tempfile.TemporaryDirectory() as tmp:
            uni = load_universe(UNIVERSE)
            state = Path(tmp) / "risk_state.json"
            now = time.time()
            rm = RiskManager(uni.risk, state)
            rm.record_exit("futures", "TIA", "SL", -2.0, now)
            ok, _ = rm.can_open("futures", "TIA", 0, now)
            self.assertTrue(ok)  # one stop-out is not enough
            rm.record_exit("futures", "TIA", "SL", -2.0, now)
            ok, reason = rm.can_open("futures", "TIA", 0, now)
            self.assertFalse(ok)
            self.assertIn("guardrail", reason)
            # fresh instance, same state file = simulated restart
            rm2 = RiskManager(uni.risk, state)
            self.assertTrue(rm2.is_blocked("TIA", now))
            ok, _ = rm2.can_open("futures", "TIA", 0, now)
            self.assertFalse(ok)
            # other symbols unaffected
            ok, _ = rm2.can_open("futures", "SAND", 0, now)
            self.assertTrue(ok)

    def test_engine_refuses_blocked_symbol(self):
        with tempfile.TemporaryDirectory() as tmp:
            uni, risk, engine = make_engine(tmp)
            now = time.time()
            risk.record_exit("futures", "NEAR", "SL", -2.0, now)
            risk.record_exit("futures", "NEAR", "SL", -2.0, now)
            self.assertIsNone(engine.open_position("futures", "NEAR", 100.0, now))
            self.assertIsNotNone(engine.open_position("futures", "UNI", 100.0, now))


class JournalPersistenceTests(unittest.TestCase):
    def test_open_close_journals_and_positions_persist(self):
        with tempfile.TemporaryDirectory() as tmp:
            _uni, _risk, engine = make_engine(tmp)
            now = time.time()
            self.assertIsNotNone(engine.open_position("spot", "SOL", 100.0, now))
            # restart: new engine over same state dir sees the position
            _u2, _r2, engine2 = make_engine(tmp)
            self.assertIsNotNone(engine2.get("spot", "SOL"))
            row = engine2.close_position("spot", "SOL", 105.0, "RSI", now + 600)
            self.assertAlmostEqual(row["pnl_pct"], 5.0)
            journal = (Path(tmp) / "journal.csv").read_text()
            self.assertIn("SOL", journal)
            self.assertIn("RSI", journal)


class ReplaySmokeTests(unittest.TestCase):
    def test_replay_on_local_futures_data(self):
        import replay
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "replay_journal.csv"
            trades = replay.run_replay(UNIVERSE, DATA_DIR, out,
                                       symbols=["TIA", "1000PEPE"])
            self.assertTrue(out.exists())
            self.assertGreaterEqual(len(trades), 1)
            for t in trades:
                self.assertIn(t["symbol"], ("TIA", "1000PEPE"))
                self.assertIn(t["exit_reason"], ("SL", "TP", "TRAIL", "TIME"))
                self.assertGreater(t["exit_price"], 0)
            # PEPE must never produce a TRAIL exit
            self.assertFalse(any(t["symbol"] == "1000PEPE"
                                 and t["exit_reason"] == "TRAIL" for t in trades))


if __name__ == "__main__":
    unittest.main()
