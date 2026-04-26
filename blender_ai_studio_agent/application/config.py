from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AgentRuntimeConfig:
    server_url: str = "http://127.0.0.1:8765"
    ollama_model: str = "ollama_chat/gemma3:4b"
    ollama_api_base: str = "http://localhost:11434"
