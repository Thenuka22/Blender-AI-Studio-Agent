from __future__ import annotations

import argparse
import sys

from .application.config import AgentRuntimeConfig
from .application.scene_generation_service import SceneGenerationService
from .core.scene_plan_json import ScenePlanJsonConverter


class ScenePlanCli:
    def __init__(self) -> None:
        self._service = SceneGenerationService()
        self._converter = ScenePlanJsonConverter()

    def run(self, args: list[str] | None = None) -> int:
        namespace = self._parser().parse_args(args)
        config = AgentRuntimeConfig(
            server_url=namespace.server_url,
            ollama_model=namespace.model,
            ollama_api_base=namespace.ollama_api_base,
        )

        result = self._service.generate_plan(namespace.prompt, config)
        print(self._converter.to_json(result.plan))
        return 0

    def _parser(self) -> argparse.ArgumentParser:
        parser = argparse.ArgumentParser(
            description="Generate a Blender AI Studio scene plan as JSON."
        )
        parser.add_argument("prompt", help="Natural language scene prompt.")
        parser.add_argument(
            "--model",
            default="ollama_chat/gemma3:4b",
            help="Ollama model. Examples: ollama_chat/gemma3:4b or gemma3:4b.",
        )
        parser.add_argument("--server-url", default="http://127.0.0.1:8765")
        parser.add_argument("--ollama-api-base", default="http://localhost:11434")
        return parser


def main() -> int:
    return ScenePlanCli().run()


if __name__ == "__main__":
    sys.exit(main())
