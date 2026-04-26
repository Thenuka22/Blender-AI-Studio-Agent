import unittest

from blender_ai_studio_agent.core.beautifier import ScenePlanBeautifier
from blender_ai_studio_agent.core.models import CameraSpec, MaterialSpec, SceneObjectSpec, ScenePlan


class ScenePlanBeautifierTests(unittest.TestCase):
    def test_adds_room_details_and_lights(self):
        material = MaterialSpec("Neutral", (0.5, 0.5, 0.5, 1.0))
        plan = ScenePlan(
            prompt="living room with sofa",
            summary="Living room",
            objects=[
                SceneObjectSpec("cube", "Sofa", (0.0, 0.0, 0.4), (2.0, 1.0, 0.5), material)
            ],
            lights=[],
            camera=CameraSpec((2.0, -3.0, 2.0), (1.0, 0.0, 0.5)),
        )

        polished = ScenePlanBeautifier().beautify(plan)
        names = {obj.name for obj in polished.objects}

        self.assertIn("Center Area Rug", names)
        self.assertIn("Back Wall", names)
        self.assertGreaterEqual(len(polished.lights), 2)


if __name__ == "__main__":
    unittest.main()
