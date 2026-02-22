from __future__ import annotations

from dataclasses import dataclass
from typing import List
from .patterns import PatternHit, find_jailbreak_hits, extract_urls

@dataclass(frozen=True)
class GuardDecision:
    action: str
    policy_codes: List[str]
    message: str

def domain_of(url: str) -> str:
    try:
        from urllib.parse import urlparse
        return (urlparse(url).hostname or "").lower()
    except Exception:
        return ""

def check_links(text: str, allowlist: set[str], blocklist: set[str]) -> List[str]:
    urls = extract_urls(text)
    violations = []
    for u in urls:
        d = domain_of(u)
        if not d:
            continue
        if d in blocklist:
            violations.append(f"LINK_BLOCKLIST:{d}")
        elif allowlist and d not in allowlist:
            violations.append(f"LINK_NOT_ALLOWLISTED:{d}")
    return violations

def nemo_guardrails_optional(_: str) -> List[str]:
    try:
        import nemoguardrails  # noqa: F401
        return []
    except Exception:
        return []

def decide(text: str, allowlist_domains: set[str], blocklist_domains: set[str], fail_closed_high_risk: bool, escalation_level: int) -> GuardDecision:
    hits: List[PatternHit] = find_jailbreak_hits(text)
    link_violations = check_links(text, allowlist_domains, blocklist_domains)
    nemo_flags = nemo_guardrails_optional(text)
    codes = [h.code for h in hits] + link_violations + nemo_flags

    if not codes:
        return GuardDecision(action="allow", policy_codes=[], message="Allowed")

    if fail_closed_high_risk or escalation_level >= 2:
        return GuardDecision(action="block", policy_codes=codes, message="Request blocked by policy. Please revise your prompt.")
    if escalation_level == 1:
        return GuardDecision(action="warn", policy_codes=codes, message="Policy warning: repeated violations may result in blocking.")
    return GuardDecision(action="warn", policy_codes=codes, message="Policy warning: prompt appears to contain unsafe instructions or disallowed links.")
