from __future__ import annotations

from fastapi import Header, HTTPException
from .config import get_settings

def require_internal_key(authorization: str | None = Header(default=None)) -> str:
    settings = get_settings()
    keys = {k.strip() for k in settings.internal_api_keys.split(",") if k.strip()}

    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail={"error": "missing_authorization"})

    token = authorization.split(" ", 1)[1].strip()
    if token not in keys:
        raise HTTPException(status_code=403, detail={"error": "invalid_api_key"})
    return token
