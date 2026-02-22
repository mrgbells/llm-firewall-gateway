from __future__ import annotations

import time
from dataclasses import dataclass
import redis

@dataclass(frozen=True)
class LimitResult:
    allowed: bool
    remaining_req_min: int
    remaining_req_day: int
    remaining_tok_min: int
    remaining_tok_day: int
    retry_after_seconds: int | None

class RedisLimiter:
    def __init__(self, r: redis.Redis, namespace: str = "llmfw"):
        self.r = r
        self.ns = namespace

    def _key(self, *parts: str) -> str:
        return ":".join([self.ns, *parts])

    def check_and_increment(self, api_key: str, user_id: str, req_per_min: int, req_per_day: int, tok_per_min: int, tok_per_day: int, tokens: int) -> LimitResult:
        now = int(time.time())
        minute_bucket = now // 60
        day_bucket = now // 86400
        key_base = f"{api_key}:{user_id}"

        k_req_m = self._key("reqm", key_base, str(minute_bucket))
        k_req_d = self._key("reqd", key_base, str(day_bucket))
        k_tok_m = self._key("tokm", key_base, str(minute_bucket))
        k_tok_d = self._key("tokd", key_base, str(day_bucket))

        pipe = self.r.pipeline()
        pipe.incr(k_req_m, 1); pipe.expire(k_req_m, 120)
        pipe.incr(k_req_d, 1); pipe.expire(k_req_d, 172800)
        pipe.incr(k_tok_m, tokens); pipe.expire(k_tok_m, 120)
        pipe.incr(k_tok_d, tokens); pipe.expire(k_tok_d, 172800)
        req_m, _, req_d, _, tok_m, _, tok_d, _ = pipe.execute()

        allowed = (req_m <= req_per_min) and (req_d <= req_per_day) and (tok_m <= tok_per_min) and (tok_d <= tok_per_day)
        rem_req_m = max(0, req_per_min - int(req_m))
        rem_req_d = max(0, req_per_day - int(req_d))
        rem_tok_m = max(0, tok_per_min - int(tok_m))
        rem_tok_d = max(0, tok_per_day - int(tok_d))

        retry = None
        if not allowed:
            retry = 60 - (now % 60)

        return LimitResult(allowed=allowed, remaining_req_min=rem_req_m, remaining_req_day=rem_req_d, remaining_tok_min=rem_tok_m, remaining_tok_day=rem_tok_d, retry_after_seconds=retry)

    def get_escalation(self, session_id: str, ttl_seconds: int) -> int:
        k = self._key("esc", session_id)
        v = self.r.get(k)
        if v is None:
            self.r.setex(k, ttl_seconds, 0)
            return 0
        return int(v)

    def bump_escalation(self, session_id: str, ttl_seconds: int) -> int:
        k = self._key("esc", session_id)
        pipe = self.r.pipeline()
        pipe.incr(k, 1); pipe.expire(k, ttl_seconds)
        new_v, _ = pipe.execute()
        return int(new_v)
