from __future__ import annotations

from pydantic import BaseModel, Field


class ScenePlanRequest(BaseModel):
    prompt: str = Field(min_length=1)
    model: str = "ollama_chat/gemma3:4b"
    ollama_api_base: str = "http://localhost:11434"


class ScenePlanResponse(BaseModel):
    plan: dict
    backend: str
