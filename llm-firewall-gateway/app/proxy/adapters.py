from __future__ import annotations
from pydantic import BaseModel
from typing import Any, Dict, List, Optional

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatCompletionsRequest(BaseModel):
    model: str
    messages: List[ChatMessage]
    user: Optional[str] = None
    stream: Optional[bool] = False

class ResponsesRequest(BaseModel):
    model: str
    input: Any
    user: Optional[str] = None

def responses_to_chat(req: ResponsesRequest) -> ChatCompletionsRequest:
    content = req.input if isinstance(req.input, str) else str(req.input)
    return ChatCompletionsRequest(model=req.model, user=req.user, messages=[ChatMessage(role="user", content=content)])

def chat_to_responses_output(text: str) -> Dict[str, Any]:
    return {"output":[{"type":"message","role":"assistant","content":[{"type":"output_text","text":text}]}]}
