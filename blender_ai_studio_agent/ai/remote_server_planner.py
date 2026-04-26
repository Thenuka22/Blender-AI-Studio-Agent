from __future__ import annotations

import json
import urllib.request

from ..application.config import AgentRuntimeConfig
from ..core.models import ScenePlan
from ..core.planner import ScenePlanner
from ..core.scene_plan_json import ScenePlanJsonConverter


class RemoteAIServerPlanner(ScenePlanner):
    """Thin Blender-side planner that delegates AI work to a local HTTP service."""

    def __init__(
        self,
        server_url: str,
        config: AgentRuntimeConfig,
        timeout_seconds: int = 60,
    ) -> None:
        self._server_url = server_url.rstrip("/")
        self._config = config
        self._timeout_seconds = timeout_seconds
        self._converter = ScenePlanJsonConverter()

    def plan(self, prompt: str) -> ScenePlan:
        response = self._post_plan_request(prompt)
        return self._converter.from_dict(prompt, response["plan"])

    def _post_plan_request(self, prompt: str) -> dict[str, object]:
        payload = json.dumps(
            {
                "prompt": prompt,
                "model": self._config.ollama_model,
                "ollama_api_base": self._config.ollama_api_base,
            }
        ).encode("utf-8")
        request = urllib.request.Request(
            f"{self._server_url}/v1/scene-plan",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        with urllib.request.urlopen(request, timeout=self._timeout_seconds) as response:
            return json.loads(response.read().decode("utf-8"))
