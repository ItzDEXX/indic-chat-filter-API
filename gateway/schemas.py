from pydantic import BaseModel, Field, field_validator
from typing import Literal

class ModerationRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=2000, description="The user message.")
    language: str = Field(default="hi-en", description="BCP-47 language tag (e.g. 'hi-en', 'hi').")

    @field_validator("text")
    @classmethod
    def strip_text(cls, v: str) -> str:
        return v.strip()

class ModerationResponse(BaseModel):
    status: Literal["safe", "toxic"]
    confidence: float = Field(..., ge=0.0, le=1.0)
    latency_ms: float
    token_count: int | None
