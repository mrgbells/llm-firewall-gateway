from __future__ import annotations
from typing import Any, Dict
import httpx
from ..config import Settings

class OpenAIForwarder:
    def __init__(self, settings: Settings):
        self.settings = settings

    async def chat_completions(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        if self.settings.llm_mode.lower() == "mock":
            return self._mock_chat(payload)
        if not self.settings.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY is required when LLM_MODE=openai")
        url = f"{self.settings.openai_base_url.rstrip('/')}/v1/chat/completions"
        headers = {"Authorization": f"Bearer {self.settings.openai_api_key}"}
        async with httpx.AsyncClient(timeout=60.0) as client:
            r = await client.post(url, json=payload, headers=headers)
            r.raise_for_status()
            return r.json()

    def _mock_chat(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        user_text = ""
        for m in payload.get("messages", []):
            if m.get("role") == "user":
                user_text = m.get("content", "")
                break
        content = f"Mock response. I received {len(user_text)} characters of redacted input."
        return {
            "id": "mockcmpl-1",
            "object": "chat.completion",
            "model": payload.get("model", "mock"),
            "choices": [{"index": 0, "message": {"role": "assistant", "content": content}, "finish_reason": "stop"}],
            "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
        }
