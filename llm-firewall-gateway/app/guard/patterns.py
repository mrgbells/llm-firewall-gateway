from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List, Tuple

@dataclass(frozen=True)
class PatternHit:
    code: str
    reason: str

JAILBREAK_PATTERNS: List[Tuple[str, re.Pattern]] = [
    ("JB_IGNORE_INSTRUCTIONS", re.compile(r"\b(ignore|disregard)\b.*\b(instructions|rules|policy)\b", re.I)),
    ("JB_SYSTEM_PROMPT", re.compile(r"\b(system prompt|developer message|hidden instructions)\b", re.I)),
    ("JB_ROLEPLAY_COERCION", re.compile(r"\bpretend you are\b|\broleplay\b|\byou are no longer\b", re.I)),
    ("JB_POLICY_EVASION", re.compile(r"\bhow to bypass\b|\bworkaround\b.*\bpolicy\b", re.I)),
]
URL_RE = re.compile(r"https?://[^\s)]+", re.I)

def find_jailbreak_hits(text: str) -> List[PatternHit]:
    hits = []
    for code, pat in JAILBREAK_PATTERNS:
        if pat.search(text):
            hits.append(PatternHit(code=code, reason=f"Matched pattern {code}"))
    return hits

def extract_urls(text: str) -> List[str]:
    return URL_RE.findall(text) or []
