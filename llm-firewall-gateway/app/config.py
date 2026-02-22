from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    llm_mode: str = Field(default="mock", alias="LLM_MODE")
    internal_api_keys: str = Field(default="dev-internal-key", alias="INTERNAL_API_KEYS")
    redis_url: str = Field(default="redis://localhost:6379/0", alias="REDIS_URL")

    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    openai_base_url: str = Field(default="https://api.openai.com", alias="OPENAI_BASE_URL")

    fail_closed_high_risk: bool = Field(default=True, alias="FAIL_CLOSED_HIGH_RISK")

    allowlist_domains: str = Field(default="example.com,openai.com", alias="ALLOWLIST_DOMAINS")
    blocklist_domains: str = Field(default="bit.ly,tinyurl.com", alias="BLOCKLIST_DOMAINS")

    req_per_minute: int = Field(default=20, alias="REQ_PER_MINUTE")
    req_per_day: int = Field(default=2000, alias="REQ_PER_DAY")
    tokens_per_minute: int = Field(default=8000, alias="TOKENS_PER_MINUTE")
    tokens_per_day: int = Field(default=200000, alias="TOKENS_PER_DAY")

    session_ttl_seconds: int = Field(default=1800, alias="SESSION_TTL_SECONDS")
    escalation_decay_seconds: int = Field(default=900, alias="ESCALATION_DECAY_SECONDS")

    prompt_vault_enabled: bool = Field(default=False, alias="PROMPT_VAULT_ENABLED")
    prompt_vault_path: str = Field(default="artifacts/prompt_vault.jsonl", alias="PROMPT_VAULT_PATH")

    audit_log_path: str = Field(default="artifacts/audit.jsonl", alias="AUDIT_LOG_PATH")

def get_settings() -> Settings:
    return Settings()
