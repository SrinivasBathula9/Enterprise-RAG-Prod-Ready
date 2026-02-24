from pydantic import BaseModel, model_validator
from typing import Optional

class ChatResponseGuard(BaseModel):
    content: str
    is_safe: bool = True
    hallucination_score: float = 0.0

    @model_validator(mode='before')
    @classmethod
    def check_safety(cls, values):
        content = values.get("content", "")
        # Very basic example guardrail logic
        # In production, use Guardrails AI or specialized models
        if "offensive_word" in content.lower():
            values["is_safe"] = False
        return values

def apply_guardrails(content: str) -> ChatResponseGuard:
    """Validate model output against safety and structure rules."""
    return ChatResponseGuard(content=content)
