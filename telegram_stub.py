"""Telegram stub: without a token/chat id every call is a no-op, so the bot
runs fine unconfigured. With both set it can SEND notifications via the Bot
API. Inbound commands (/status, /positions, /closeall) are recognised by
`parse_command` but polling for them is out of scope for v1 — the text
builders below are what those commands would reply with.
"""
import json
import urllib.request


class Telegram:
    def __init__(self, token="", chat_id=""):
        self.token = token or ""
        self.chat_id = str(chat_id or "")
        self.enabled = bool(self.token and self.chat_id)

    def send(self, text: str) -> bool:
        if not self.enabled:
            return False
        url = f"https://api.telegram.org/bot{self.token}/sendMessage"
        data = json.dumps({"chat_id": self.chat_id, "text": text}).encode()
        req = urllib.request.Request(url, data=data,
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                return resp.status == 200
        except Exception:
            return False

    @staticmethod
    def parse_command(text: str):
        t = (text or "").strip().lower()
        for cmd in ("/status", "/positions", "/closeall"):
            if t.startswith(cmd):
                return cmd
        return None

    @staticmethod
    def status_text(engine, risk) -> str:
        return (f"Specialist Bot (paper): {len(engine.positions)} open "
                f"positions, journal: {engine.journal_path}")

    @staticmethod
    def positions_text(engine) -> str:
        if not engine.positions:
            return "No open paper positions."
        lines = [f"{p['module']} {p['symbol']} @ {p['entry_price']}"
                 for p in engine.positions.values()]
        return "Open paper positions:\n" + "\n".join(lines)
