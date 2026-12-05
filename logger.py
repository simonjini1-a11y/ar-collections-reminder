"""Structured run log — a plain list here; a file/DB-backed log in production,
used as proof of who was reminded, about what, and when."""

from datetime import datetime


class RunLogger:
    def __init__(self):
        self.events = []

    def log_sent(self, doc_num, email):
        self.events.append({
            "ts": datetime.now().isoformat(),
            "type": "sent",
            "doc_num": doc_num,
            "to": email,
        })

    def log_skip(self, doc_num, reason):
        self.events.append({
            "ts": datetime.now().isoformat(),
            "type": "skipped",
            "doc_num": doc_num,
            "reason": reason,
        })
