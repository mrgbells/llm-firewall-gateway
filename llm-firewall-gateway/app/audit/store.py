from __future__ import annotations
from pathlib import Path
from typing import Any, Dict
import orjson

class PromptVault:
    def __init__(self, path: str):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def write(self, record: Dict[str, Any]) -> None:
        with self.path.open("a", encoding="utf-8") as f:
            f.write(orjson.dumps(record).decode("utf-8") + "\n")
