import json
import unittest
from unittest.mock import patch

from blender_ai_studio_agent.ai.remote_server_planner import RemoteAIServerPlanner
from blender_ai_studio_agent.application.config import AgentRuntimeConfig


class FakeResponse:
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        return False

    def read(self):
        return json.dumps(
            {
                "plan": {
                    "summary": "Server plan",
                    "objects": [],
                    "lights": [],
                    "camera": {},
                },
                "backend": "ollama",
            }
        ).encode("utf-8")


class RemoteAIServerPlannerTests(unittest.TestCase):
    def test_posts_prompt_and_ollama_model_config(self):
        config = AgentRuntimeConfig(
            server_url="http://127.0.0.1:8765",
            ollama_model="ollama_chat/gemma3:4b",
        )
        planner = RemoteAIServerPlanner("http://127.0.0.1:8765", config)

        with patch("urllib.request.urlopen", return_value=FakeResponse()) as urlopen:
            plan = planner.plan("small office")

        request = urlopen.call_args.args[0]
        payload = json.loads(request.data.decode("utf-8"))

        self.assertEqual(plan.summary, "Server plan")
        self.assertEqual(payload["prompt"], "small office")
        self.assertEqual(payload["model"], "ollama_chat/gemma3:4b")
        self.assertEqual(set(payload), {"prompt", "model", "ollama_api_base"})


if __name__ == "__main__":
    unittest.main()
