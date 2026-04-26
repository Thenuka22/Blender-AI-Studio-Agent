from __future__ import annotations

import json
import re
from typing import Any

from .models import CameraSpec, LightSpec, MaterialSpec, SceneObjectSpec, ScenePlan
from .presets import ScenePresetFactory


class ScenePlanJsonConverter:
    def __init__(self) -> None:
        self._presets = ScenePresetFactory()

    def schema_instruction(self) -> str:
        return (
            "Return only JSON with keys: summary, objects, lights, camera. "
            "objects is a list of either primitive objects or preset objects. "
            "Primitive object format: {kind,name,location,scale,rotation_euler,material,asset_path}. "
            "Preset object format: {preset,count,name,location,scale,rotation_euler,material}. "
            "material is {name,color,roughness,metallic}. "
            "lights is a list of {type,name,location,energy,size}. "
            "camera is {name,location,rotation_euler,lens}. "
            "Supported object kinds: cube, plane, sphere, cylinder, cone, asset. "
            "Supported presets: chair, sofa, table, bed, plant, lamp, window, shelf, rug. "
            "Use preset/count for common furniture and preserve requested quantities exactly."
        )

    def from_response(self, prompt: str, response: object) -> ScenePlan:
        raw_text = self._response_text(response)
        data = json.loads(self._extract_json(raw_text))
        return self.from_dict(prompt, data)

    def from_dict(self, prompt: str, data: dict[str, Any]) -> ScenePlan:
        return ScenePlan(
            prompt=prompt,
            summary=str(data.get("summary", "AI generated Blender scene.")),
            objects=self._objects(data.get("objects", [])),
            lights=[self._light(item) for item in data.get("lights", [])],
            camera=self._camera(data.get("camera", {})),
            render_resolution=self._resolution(data.get("render_resolution", (1280, 720))),
            save_filename=str(data.get("save_filename", "ai_studio_scene.blend")),
        )

    def to_dict(self, plan: ScenePlan) -> dict[str, Any]:
        return {
            "prompt": plan.prompt,
            "summary": plan.summary,
            "objects": [
                {
                    "kind": item.kind,
                    "name": item.name,
                    "location": item.location,
                    "scale": item.scale,
                    "rotation_euler": item.rotation_euler,
                    "asset_path": item.asset_path,
                    "material": {
                        "name": item.material.name,
                        "color": item.material.color,
                        "roughness": item.material.roughness,
                        "metallic": item.material.metallic,
                    },
                }
                for item in plan.objects
            ],
            "lights": [
                {
                    "type": item.type,
                    "name": item.name,
                    "location": item.location,
                    "energy": item.energy,
                    "size": item.size,
                }
                for item in plan.lights
            ],
            "camera": {
                "name": plan.camera.name,
                "location": plan.camera.location,
                "rotation_euler": plan.camera.rotation_euler,
                "lens": plan.camera.lens,
            },
            "render_resolution": plan.render_resolution,
            "save_filename": plan.save_filename,
        }

    def to_json(self, plan: ScenePlan) -> str:
        return json.dumps(self.to_dict(plan), indent=2)

    def _response_text(self, response: object) -> str:
        if isinstance(response, str):
            return response

        for attr in ("raw", "content", "text", "output"):
            value = getattr(response, attr, None)
            if value:
                return str(value)

        return str(response)

    def _extract_json(self, text: str) -> str:
        fenced = re.search(r"```(?:json)?\s*(.*?)```", text, re.DOTALL | re.IGNORECASE)
        if fenced:
            return fenced.group(1).strip()

        start = text.find("{")
        end = text.rfind("}")
        if start == -1 or end == -1 or end <= start:
            raise ValueError("No JSON object found in planner response.")

        return text[start : end + 1]

    def _objects(self, values: Any) -> list[SceneObjectSpec]:
        objects: list[SceneObjectSpec] = []
        for item in values:
            if not isinstance(item, dict):
                continue
            objects.extend(self._object_or_preset(item))

        return objects

    def _object_or_preset(self, data: dict[str, Any]) -> list[SceneObjectSpec]:
        preset = str(data.get("preset", "")).strip().lower()
        if preset:
            return self._presets.create(
                preset=preset,
                count=self._count(data.get("count", 1)),
                name=str(data.get("name", preset.title())),
                location=self._vector(data.get("location", (0.0, 0.0, 0.0))),
                scale=self._vector(data.get("scale", (1.0, 1.0, 1.0))),
                rotation_euler=self._vector(data.get("rotation_euler", (0.0, 0.0, 0.0))),
                material=self._material(data.get("material", {})),
            )

        return [self._object(data)]

    def _object(self, data: dict[str, Any]) -> SceneObjectSpec:
        return SceneObjectSpec(
            kind=str(data.get("kind", "cube")),
            name=str(data.get("name", "AI Object")),
            location=self._vector(data.get("location", (0.0, 0.0, 0.0))),
            scale=self._vector(data.get("scale", (1.0, 1.0, 1.0))),
            rotation_euler=self._vector(data.get("rotation_euler", (0.0, 0.0, 0.0))),
            material=self._material(data.get("material", {})),
            asset_path=str(data.get("asset_path", "")),
        )

    def _material(self, data: dict[str, Any]) -> MaterialSpec:
        return MaterialSpec(
            name=str(data.get("name", "AI Material")),
            color=self._color(data.get("color", (0.8, 0.8, 0.8, 1.0))),
            roughness=float(data.get("roughness", 0.45)),
            metallic=float(data.get("metallic", 0.0)),
        )

    def _light(self, data: dict[str, Any]) -> LightSpec:
        return LightSpec(
            type=str(data.get("type", "AREA")),
            name=str(data.get("name", "AI Light")),
            location=self._vector(data.get("location", (0.0, -3.0, 4.0))),
            energy=float(data.get("energy", 500.0)),
            size=float(data.get("size", 4.0)),
        )

    def _camera(self, data: dict[str, Any]) -> CameraSpec:
        return CameraSpec(
            name=str(data.get("name", "AI Studio Camera")),
            location=self._vector(data.get("location", (5.0, -6.0, 4.0))),
            rotation_euler=self._vector(data.get("rotation_euler", (1.1, 0.0, 0.7))),
            lens=float(data.get("lens", 35.0)),
        )

    def _vector(self, values: Any) -> tuple[float, float, float]:
        sequence = list(values)[:3]
        if len(sequence) != 3:
            raise ValueError("Expected a 3D vector.")

        return (float(sequence[0]), float(sequence[1]), float(sequence[2]))

    def _color(self, values: Any) -> tuple[float, float, float, float]:
        sequence = list(values)[:4]
        if len(sequence) == 3:
            sequence.append(1.0)
        if len(sequence) != 4:
            raise ValueError("Expected RGB or RGBA color.")

        return (
            float(sequence[0]),
            float(sequence[1]),
            float(sequence[2]),
            float(sequence[3]),
        )

    def _resolution(self, values: Any) -> tuple[int, int]:
        sequence = list(values)[:2]
        if len(sequence) != 2:
            return (1280, 720)

        return (int(sequence[0]), int(sequence[1]))

    def _count(self, value: Any) -> int:
        try:
            return max(1, min(int(value), 12))
        except (TypeError, ValueError):
            return 1
