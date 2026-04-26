from __future__ import annotations

import math

from .models import CameraSpec, LightSpec, MaterialSpec, SceneObjectSpec, ScenePlan


class ScenePlanBeautifier:
    """Adds common room details and improves composition after AI planning."""

    def beautify(self, plan: ScenePlan) -> ScenePlan:
        objects = list(plan.objects)
        objects = self._spread_overlapping_objects(objects)
        objects.extend(self._room_details(plan, objects))
        lights = self._lights(plan.lights)
        camera = self._camera(plan.camera, objects)

        return ScenePlan(
            prompt=plan.prompt,
            summary=plan.summary,
            objects=objects,
            lights=lights,
            camera=camera,
            render_resolution=plan.render_resolution,
            save_filename=plan.save_filename,
        )

    def _spread_overlapping_objects(self, objects: list[SceneObjectSpec]) -> list[SceneObjectSpec]:
        occupied: dict[tuple[int, int], int] = {}
        spread: list[SceneObjectSpec] = []
        for obj in objects:
            if obj.kind == "asset":
                spread.append(obj)
                continue

            key = (round(obj.location[0] * 2), round(obj.location[1] * 2))
            seen = occupied.get(key, 0)
            occupied[key] = seen + 1
            if seen == 0 or obj.location[2] > 0.2:
                spread.append(obj)
                continue

            angle = seen * 2.39996
            distance = 0.55 + seen * 0.18
            spread.append(
                SceneObjectSpec(
                    kind=obj.kind,
                    name=obj.name,
                    location=(
                        obj.location[0] + math.cos(angle) * distance,
                        obj.location[1] + math.sin(angle) * distance,
                        obj.location[2],
                    ),
                    scale=obj.scale,
                    material=obj.material,
                    rotation_euler=obj.rotation_euler,
                    asset_path=obj.asset_path,
                )
            )

        return spread

    def _room_details(
        self, plan: ScenePlan, objects: list[SceneObjectSpec]
    ) -> list[SceneObjectSpec]:
        text = f"{plan.prompt} {plan.summary}".lower()
        if not any(word in text for word in ("room", "living", "bedroom", "office", "interior")):
            return []

        names = " ".join(obj.name.lower() for obj in objects)
        extras: list[SceneObjectSpec] = []
        wall = MaterialSpec("Warm Gallery Wall", (0.82, 0.79, 0.71, 1.0), 0.72)
        floor = MaterialSpec("Soft Oak Floor", (0.48, 0.34, 0.20, 1.0), 0.55)
        trim = MaterialSpec("Satin White Trim", (0.9, 0.88, 0.82, 1.0), 0.42)
        glass = MaterialSpec("Pale Window Glass", (0.58, 0.78, 0.95, 0.45), 0.08)
        rug = MaterialSpec("Muted Woven Rug", (0.55, 0.18, 0.16, 1.0), 0.9)

        if "floor" not in names and "ground" not in names:
            extras.append(self._obj("cube", "Polished Wood Floor", (0, 0, -0.02), (8, 7, 0.04), floor))
        if "wall" not in names:
            extras.extend(
                [
                    self._obj("cube", "Back Wall", (0, 3.0, 1.5), (8, 0.10, 3), wall),
                    self._obj("cube", "Left Wall", (-4.0, 0, 1.5), (0.10, 6, 3), wall),
                    self._obj("cube", "Baseboard Back", (0, 2.93, 0.16), (8, 0.08, 0.12), trim),
                    self._obj("cube", "Baseboard Left", (-3.93, 0, 0.16), (0.08, 6, 0.12), trim),
                ]
            )
        if "rug" not in names:
            extras.append(self._obj("cube", "Center Area Rug", (0, -0.35, 0.025), (3.2, 2.1, 0.035), rug))
        if "window" not in names:
            extras.extend(
                [
                    self._obj("cube", "Window Glass", (-3.94, 0.25, 1.65), (0.04, 1.35, 0.9), glass),
                    self._obj("cube", "Window Trim", (-3.91, 0.25, 1.65), (0.05, 1.52, 1.08), trim),
                ]
            )

        return extras

    def _lights(self, lights: list[LightSpec]) -> list[LightSpec]:
        if not lights:
            return [
                LightSpec("AREA", "Large Warm Key Light", (-2.8, -3.8, 4.6), 650.0, 5.0),
                LightSpec("POINT", "Soft Practical Glow", (2.6, -1.6, 1.8), 95.0, 2.0),
            ]

        polished = [
            LightSpec(
                type=light.type,
                name=light.name,
                location=light.location,
                energy=max(light.energy, 450.0 if light.type.upper() == "AREA" else 80.0),
                size=max(light.size, 3.0 if light.type.upper() == "AREA" else 1.0),
            )
            for light in lights
        ]
        if len(polished) == 1:
            polished.append(LightSpec("POINT", "Warm Accent Light", (2.7, -2.4, 2.0), 85.0, 2.0))

        return polished

    def _camera(self, camera: CameraSpec, objects: list[SceneObjectSpec]) -> CameraSpec:
        if not objects:
            return camera

        xs = [obj.location[0] for obj in objects]
        ys = [obj.location[1] for obj in objects]
        width = max(max(xs) - min(xs), 2.5)
        depth = max(max(ys) - min(ys), 2.5)
        center_x = (max(xs) + min(xs)) / 2
        center_y = (max(ys) + min(ys)) / 2
        distance = max(width, depth) * 1.15 + 3.0

        return CameraSpec(
            name=camera.name,
            location=(center_x + distance * 0.62, center_y - distance, max(2.6, distance * 0.42)),
            rotation_euler=(1.08, 0.0, 0.58),
            lens=32.0 if max(width, depth) > 5 else 38.0,
        )

    def _obj(
        self,
        kind: str,
        name: str,
        location: tuple[float, float, float],
        scale: tuple[float, float, float],
        material: MaterialSpec,
    ) -> SceneObjectSpec:
        return SceneObjectSpec(
            kind=kind,
            name=name,
            location=location,
            scale=scale,
            material=material,
        )
