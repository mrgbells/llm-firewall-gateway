from __future__ import annotations

import re
from collections import defaultdict
from .models import RedactionEntity, RedactionResult, RedactionSummary

EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_RE = re.compile(r"\b(\+?\d{1,3}[-.\s]?)?(\(?\d{2,3}\)?[-.\s]?)\d{3}[-.\s]?\d{4}\b")
SSN_LIKE_RE = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")

def redact_regex(text: str) -> RedactionResult:
    entities = []
    counts = defaultdict(int)

    def _sub(pattern, label):
        nonlocal text, entities, counts
        idx = 0
        while True:
            m = pattern.search(text)
            if not m:
                break
            idx += 1
            replacement = f"[{label}_{idx}]"
            start, end = m.start(), m.end()
            entities.append(RedactionEntity(entity_type=label, start=start, end=end, replacement=replacement))
            counts[label] += 1
            text = text[:start] + replacement + text[end:]

    _sub(EMAIL_RE, "EMAIL")
    _sub(PHONE_RE, "PHONE")
    _sub(SSN_LIKE_RE, "SSN")

    return RedactionResult(
        redacted_text=text,
        entities=entities,
        summary=RedactionSummary(total_entities=len(entities), by_type=dict(counts)),
    )
