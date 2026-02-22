from __future__ import annotations

from collections import defaultdict
from .models import RedactionEntity, RedactionResult, RedactionSummary

def presidio_available() -> bool:
    try:
        import presidio_analyzer  # noqa: F401
        import presidio_anonymizer  # noqa: F401
        return True
    except Exception:
        return False

def redact_presidio(text: str) -> RedactionResult:
    if not presidio_available():
        return RedactionResult(redacted_text=text, entities=[], summary=RedactionSummary(total_entities=0, by_type={}))

    from presidio_analyzer import AnalyzerEngine
    analyzer = AnalyzerEngine()
    results = analyzer.analyze(text=text, language="en")

    counts = defaultdict(int)
    entities = []
    redacted = text
    for r in sorted(results, key=lambda x: x.start, reverse=True):
        label = r.entity_type
        counts[label] += 1
        rep = f"[{label}_{counts[label]}]"
        redacted = redacted[:r.start] + rep + redacted[r.end:]
        entities.append(RedactionEntity(entity_type=label, start=r.start, end=r.end, replacement=rep))
    entities.reverse()

    return RedactionResult(
        redacted_text=redacted,
        entities=entities,
        summary=RedactionSummary(total_entities=len(entities), by_type=dict(counts)),
    )
