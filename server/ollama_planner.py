from __future__ import annotations

import json
import os
import urllib.request

from blender_ai_studio_agent.core.models import ScenePlan
from blender_ai_studio_agent.core.scene_plan_json import ScenePlanJsonConverter


class OllamaScenePlanner:
    def __init__(
        self,
        model: str,
        api_base: str = "http://localhost:11434",
        api_key: str | None = None,
    ) -> None:
        self._model = self._normalize_model(model)
        self._api_base = api_base.rstrip("/")
        self._api_key = api_key if api_key is not None else os.environ.get("OLLAMA_API_KEY", "")
        self._converter = ScenePlanJsonConverter()

    def plan(self, prompt: str) -> ScenePlan:
        response_text = self._chat(prompt)
        return self._converter.from_response(prompt, response_text)

    def _chat(self, prompt: str) -> str:
        payload = json.dumps(
            {
                "model": self._model,
                "stream": False,
                "messages": [
                    {
                        "role": "system",
                        "content": self._system_prompt(),
                    },
                    {
                        "role": "user",
                        "content": prompt,
                    },
                ],
                "options": {
                    "temperature": 0.2,
                },
            }
        ).encode("utf-8")
        request = urllib.request.Request(
            self._chat_url(),
            data=payload,
            headers=self._headers(),
            method="POST",
        )

        with urllib.request.urlopen(request, timeout=120) as response:
            data = json.loads(response.read().decode("utf-8"))

        message = data.get("message", {})
        content = message.get("content", "")
        if not content:
            raise ValueError("Ollama returned an empty response.")

        return str(content)

    def _system_prompt(self) -> str:
        return (
            "You generate executable Blender scene plans as JSON. "
            "Return only one JSON object, with no markdown or commentary. "
            f"{self._converter.schema_instruction()} "
            "Prefer presets for common objects instead of hand-building them from primitives: "
            "chair, sofa, table, bed, plant, lamp, window, shelf, rug. "
            "Use count for repeated furniture. If the user asks for 3 chairs, return one "
            "chair preset with count 3 or three separate chair presets. "
            "Use primitive objects for walls, floors, decor, and custom shapes. "
            "Use kind asset with asset_path only when the user provides a real .blend, .fbx, "
            "or .glb/.gltf path. Never invent asset paths. "
            "Create balanced locations so objects do not overlap. Always include warm, useful "
            "lighting and a camera looking at the main composition."
        )

    def _normalize_model(self, model: str) -> str:
        cleaned = model.strip() or "gemma3:4b"
        if cleaned.startswith("ollama_chat/"):
            return cleaned.removeprefix("ollama_chat/")

        return cleaned

    def _chat_url(self) -> str:
        if self._api_base.endswith("/api"):
            return f"{self._api_base}/chat"

        return f"{self._api_base}/api/chat"

    def _headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self._api_key.strip():
            headers["Authorization"] = f"Bearer {self._api_key.strip()}"

        return headers
