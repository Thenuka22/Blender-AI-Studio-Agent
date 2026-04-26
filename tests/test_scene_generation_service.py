import unittest

from blender_ai_studio_agent.application.config import AgentRuntimeConfig
from blender_ai_studio_agent.application.scene_generation_service import SceneGenerationService
from blender_ai_studio_agent.core.models import CameraSpec, LightSpec, MaterialSpec, SceneObjectSpec, ScenePlan


class FakePlanner:
    def plan(self, prompt: str) -> ScenePlan:
        material = MaterialSpec("Matte White", (0.8, 0.8, 0.8, 1.0))
        return ScenePlan(
            prompt=prompt,
            summary="Fake Ollama plan",
            objects=[
                SceneObjectSpec("cube", "Chair Seat", (0.0, 0.0, 0.5), (1.0, 1.0, 0.2), material)
            ],
            lights=[LightSpec("AREA", "Key Light", (0.0, -3.0, 4.0), 500.0)],
            camera=CameraSpec((4.5, -5.5, 3.2), (1.08, 0.0, 0.68)),
        )


class FakePlannerFactory:
    def create(self, config: AgentRuntimeConfig) -> FakePlanner:
        return FakePlanner()


class SceneGenerationServiceTests(unittest.TestCase):
    def test_generates_reviewed_ollama_plan(self):
        result = SceneGenerationService(planner_factory=FakePlannerFactory()).generate_plan(
            "minimal room with a desk",
            AgentRuntimeConfig(ollama_model="ollama_chat/gemma3:4b"),
        )

        self.assertTrue(result.plan.objects)
        self.assertTrue(result.plan.lights)
        self.assertIn("Backend: Ollama AI Server", result.log)
        self.assertIn("Model: ollama_chat/gemma3:4b", result.log)


if __name__ == "__main__":
    unittest.main()
