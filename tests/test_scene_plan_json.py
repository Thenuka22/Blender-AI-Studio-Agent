import unittest

from blender_ai_studio_agent.core.scene_plan_json import ScenePlanJsonConverter


class ScenePlanJsonConverterTests(unittest.TestCase):
    def setUp(self):
        self.converter = ScenePlanJsonConverter()

    def test_parses_fenced_json_response(self):
        plan = self.converter.from_response(
            "desk prompt",
            """
            ```json
            {
              "summary": "Desk scene",
              "objects": [
                {
                  "kind": "cube",
                  "name": "Desk",
                  "location": [0, 0, 1],
                  "scale": [2, 1, 0.1],
                  "material": {
                    "name": "Wood",
                    "color": [0.5, 0.3, 0.1],
                    "roughness": 0.5,
                    "metallic": 0
                  }
                }
              ],
              "lights": [],
              "camera": {}
            }
            ```
            """,
        )

        self.assertEqual(plan.summary, "Desk scene")
        self.assertEqual(plan.objects[0].material.color, (0.5, 0.3, 0.1, 1.0))

    def test_serializes_plan_to_json(self):
        plan = self.converter.from_dict(
            "prompt",
            {
                "summary": "Simple",
                "objects": [],
                "lights": [],
                "camera": {},
            },
        )

        json_text = self.converter.to_json(plan)

        self.assertIn('"summary": "Simple"', json_text)
        self.assertIn('"camera"', json_text)

    def test_expands_preset_count(self):
        plan = self.converter.from_dict(
            "prompt",
            {
                "summary": "Chairs",
                "objects": [
                    {
                        "preset": "chair",
                        "count": 3,
                        "name": "Dining Chair",
                        "location": [0, 0, 0],
                        "scale": [1, 1, 1],
                    }
                ],
                "lights": [],
                "camera": {},
            },
        )

        seat_names = [obj.name for obj in plan.objects if "Seat" in obj.name]
        self.assertEqual(len(seat_names), 3)

    def test_parses_asset_path(self):
        plan = self.converter.from_dict(
            "prompt",
            {
                "summary": "Asset",
                "objects": [
                    {
                        "kind": "asset",
                        "name": "Imported Chair",
                        "asset_path": "//assets/chair.glb",
                    }
                ],
                "lights": [],
                "camera": {},
            },
        )

        self.assertEqual(plan.objects[0].asset_path, "//assets/chair.glb")


if __name__ == "__main__":
    unittest.main()
