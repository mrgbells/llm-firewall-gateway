from __future__ import annotations
from pathlib import Path
from typing import Any, Dict
import orjson
from ..utils import now_ms, sha256_hex
from ..config import Settings

class AuditLogger:
    def __init__(self, settings: Settings):
        self.path = Path(settings.audit_log_path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.prev_hash = "0" * 64

    def write(self, event: Dict[str, Any]) -> None:
        event = dict(event)
        event["ts_ms"] = now_ms()
        event["prev_hash"] = self.prev_hash
        payload = orjson.dumps(event).decode("utf-8")
        entry_hash = sha256_hex(payload)
        event["entry_hash"] = entry_hash
        self.prev_hash = entry_hash
        with self.path.open("a", encoding="utf-8") as f:
            f.write(orjson.dumps(event).decode("utf-8") + "\n")
