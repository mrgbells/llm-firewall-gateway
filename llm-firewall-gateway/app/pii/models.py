from __future__ import annotations

from pydantic import BaseModel
from typing import List, Dict

class RedactionEntity(BaseModel):
    entity_type: str
    start: int
    end: int
    replacement: str

class RedactionSummary(BaseModel):
    total_entities: int
    by_type: Dict[str, int]

class RedactionResult(BaseModel):
    redacted_text: str
    entities: List[RedactionEntity]
    summary: RedactionSummary
