from __future__ import annotations

import os

from blender_ai_studio_agent.core.scene_plan_json import ScenePlanJsonConverter

from .models import ScenePlanRequest, ScenePlanResponse
from .ollama_planner import OllamaScenePlanner


class ScenePlanServerService:
    def __init__(self) -> None:
        self._converter = ScenePlanJsonConverter()

    def generate(self, request: ScenePlanRequest) -> ScenePlanResponse:
        planner = OllamaScenePlanner(
            model=request.model,
            api_base=request.ollama_api_base,
            api_key=os.environ.get("OLLAMA_API_KEY", ""),
        )
        plan = planner.plan(request.prompt)

        return ScenePlanResponse(
            plan=self._converter.to_dict(plan),
            backend="ollama",
        )
