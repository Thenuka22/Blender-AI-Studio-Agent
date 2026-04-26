from __future__ import annotations

from typing import Protocol

from .models import ScenePlan


class ScenePlanner(Protocol):
    def plan(self, prompt: str) -> ScenePlan:
        """Convert a natural language prompt into a structured scene plan."""
        ...
