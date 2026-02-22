from __future__ import annotations

from fastapi import Depends, FastAPI, HTTPException, Response
import redis

from .config import get_settings
from .auth import require_internal_key
from .utils import new_request_id
from .pii.regex_redactor import redact_regex
from .pii.presidio_redactor import redact_presidio
from .guard.decision import decide
from .rate_limit.cost_estimator import estimate_tokens
from .rate_limit.redis_limit import RedisLimiter
from .proxy.adapters import ChatCompletionsRequest, ResponsesRequest, responses_to_chat, chat_to_responses_output
from .proxy.openai_client import OpenAIForwarder
from .audit.logger import AuditLogger
from .audit.store import PromptVault

app = FastAPI(title="LLM Firewall Gateway", version="0.1.0")

@app.get("/healthz")
def healthz():
    return {"ok": True}

def _flatten_messages(req: ChatCompletionsRequest) -> str:
    return "\n".join([f"{m.role}: {m.content}" for m in req.messages])

@app.post("/v1/chat/completions")
async def chat_completions(req: ChatCompletionsRequest, response: Response, api_key: str = Depends(require_internal_key)):
    settings = get_settings()
    request_id = new_request_id()

    r = redis.Redis.from_url(settings.redis_url, decode_responses=True)
    limiter = RedisLimiter(r)
    audit = AuditLogger(settings)
    vault = PromptVault(settings.prompt_vault_path) if settings.prompt_vault_enabled else None

    user_id = req.user or "anonymous"
    session_id = f"{api_key}:{user_id}"

    raw_text = _flatten_messages(req)

    rx = redact_regex(raw_text)
    pr = redact_presidio(rx.redacted_text)
    redacted_text = pr.redacted_text

    est_tokens = estimate_tokens(redacted_text)

    esc = limiter.get_escalation(session_id, ttl_seconds=settings.session_ttl_seconds)

    allowlist = {d.strip().lower() for d in settings.allowlist_domains.split(",") if d.strip()}
    blocklist = {d.strip().lower() for d in settings.blocklist_domains.split(",") if d.strip()}

    decision = decide(redacted_text, allowlist, blocklist, settings.fail_closed_high_risk, esc)

    if decision.action in {"warn", "block"}:
        esc = limiter.bump_escalation(session_id, ttl_seconds=settings.session_ttl_seconds)

    lim = limiter.check_and_increment(
        api_key=api_key,
        user_id=user_id,
        req_per_min=settings.req_per_minute,
        req_per_day=settings.req_per_day,
        tok_per_min=settings.tokens_per_minute,
        tok_per_day=settings.tokens_per_day,
        tokens=est_tokens,
    )

    response.headers["x-request-id"] = request_id
    response.headers["x-ratelimit-remaining-requests-minute"] = str(lim.remaining_req_min)
    response.headers["x-ratelimit-remaining-requests-day"] = str(lim.remaining_req_day)
    response.headers["x-ratelimit-remaining-tokens-minute"] = str(lim.remaining_tok_min)
    response.headers["x-ratelimit-remaining-tokens-day"] = str(lim.remaining_tok_day)
    if lim.retry_after_seconds is not None:
        response.headers["retry-after"] = str(lim.retry_after_seconds)

    audit.write({
        "request_id": request_id,
        "api_key_fingerprint": api_key[:4] + "...",
        "user_id": user_id,
        "session_id": session_id,
        "redaction": {"regex": rx.summary.model_dump(), "presidio": pr.summary.model_dump()},
        "guard": {"action": decision.action, "policy_codes": decision.policy_codes, "escalation_level": esc},
        "rate_limit": lim.__dict__,
        "llm_mode": settings.llm_mode,
        "prompt_redacted": redacted_text[:2000],
    })

    if vault is not None:
        vault.write({"request_id": request_id, "user_id": user_id, "prompt_raw": raw_text})

    if not lim.allowed:
        raise HTTPException(status_code=429, detail={"error": "rate_limited", "request_id": request_id, "governance": {"rate_limit": lim.__dict__}})

    if decision.action == "block":
        raise HTTPException(status_code=403, detail={"error": "policy_block", "message": decision.message, "request_id": request_id, "policy_codes": decision.policy_codes})

    forwarder = OpenAIForwarder(settings)

    redacted_messages = []
    for m in req.messages:
        rxm = redact_regex(m.content)
        prm = redact_presidio(rxm.redacted_text)
        redacted_messages.append({"role": m.role, "content": prm.redacted_text})

    payload = {"model": req.model, "messages": redacted_messages, "user": user_id, "stream": bool(req.stream)}
    upstream = await forwarder.chat_completions(payload)

    return {**upstream, "governance": {"request_id": request_id, "redaction_summary": {"regex": rx.summary.model_dump(), "presidio": pr.summary.model_dump()}, "guard": {"action": decision.action, "policy_codes": decision.policy_codes, "escalation_level": esc}, "rate_limit": lim.__dict__}}

@app.post("/v1/responses")
async def responses_endpoint(req: ResponsesRequest, response: Response, api_key: str = Depends(require_internal_key)):
    chat_req = responses_to_chat(req)
    out = await chat_completions(chat_req, response=response, api_key=api_key)
    assistant_text = ""
    try:
        assistant_text = out["choices"][0]["message"]["content"]
    except Exception:
        pass
    return {"id": out.get("id", "resp-1"), "object": "response", "model": out.get("model", req.model), **chat_to_responses_output(assistant_text), "governance": out.get("governance", {})}
