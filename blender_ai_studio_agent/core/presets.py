from __future__ import annotations

from .models import MaterialSpec, SceneObjectSpec, Vector3


class ScenePresetFactory:
    SUPPORTED_PRESETS = ("chair", "sofa", "table", "bed", "plant", "lamp", "window", "shelf", "rug")

    def create(
        self,
        preset: str,
        count: int,
        name: str,
        location: Vector3,
        scale: Vector3,
        rotation_euler: Vector3,
        material: MaterialSpec,
    ) -> list[SceneObjectSpec]:
        preset_name = preset.lower().strip()
        count = max(1, min(count, 12))
        objects: list[SceneObjectSpec] = []

        for index in range(count):
            x_offset = (index - (count - 1) / 2) * max(1.15 * scale[0], 0.9)
            base = (location[0] + x_offset, location[1], location[2])
            label = f"{name} {index + 1}" if count > 1 else name
            objects.extend(
                self._single_preset(
                    preset_name,
                    label,
                    base,
                    scale,
                    rotation_euler,
                    material,
                )
            )

        return objects

    def _single_preset(
        self,
        preset: str,
        name: str,
        location: Vector3,
        scale: Vector3,
        rotation_euler: Vector3,
        material: MaterialSpec,
    ) -> list[SceneObjectSpec]:
        presets = {
            "chair": self._chair,
            "sofa": self._sofa,
            "table": self._table,
            "bed": self._bed,
            "plant": self._plant,
            "lamp": self._lamp,
            "window": self._window,
            "shelf": self._shelf,
            "rug": self._rug,
        }
        creator = presets.get(preset)
        if creator is None:
            return []

        return creator(name, location, scale, rotation_euler, material)

    def _chair(
        self, name: str, loc: Vector3, scale: Vector3, rot: Vector3, material: MaterialSpec
    ) -> list[SceneObjectSpec]:
        fabric = self._material_or(material, "Soft Chair Fabric", (0.22, 0.25, 0.27, 1.0), 0.82)
        wood = MaterialSpec("Warm Wood Legs", (0.42, 0.25, 0.12, 1.0), 0.5)
        return [
            self._obj("cube", f"{name} Seat", loc, scale, (0.85, 0.78, 0.18), fabric, rot, (0, 0, 0.45)),
            self._obj("cube", f"{name} Back", loc, scale, (0.85, 0.14, 0.95), fabric, rot, (0, 0.34, 0.95)),
            self._obj("cube", f"{name} Left Front Leg", loc, scale, (0.10, 0.10, 0.55), wood, rot, (-0.32, -0.25, 0.18)),
            self._obj("cube", f"{name} Right Front Leg", loc, scale, (0.10, 0.10, 0.55), wood, rot, (0.32, -0.25, 0.18)),
            self._obj("cube", f"{name} Left Rear Leg", loc, scale, (0.10, 0.10, 0.65), wood, rot, (-0.32, 0.26, 0.22)),
            self._obj("cube", f"{name} Right Rear Leg", loc, scale, (0.10, 0.10, 0.65), wood, rot, (0.32, 0.26, 0.22)),
        ]

    def _sofa(
        self, name: str, loc: Vector3, scale: Vector3, rot: Vector3, material: MaterialSpec
    ) -> list[SceneObjectSpec]:
        fabric = self._material_or(material, "Textured Sofa Fabric", (0.16, 0.23, 0.30, 1.0), 0.88)
        return [
            self._obj("cube", f"{name} Base", loc, scale, (2.5, 0.9, 0.35), fabric, rot, (0, 0, 0.35)),
            self._obj("cube", f"{name} Back", loc, scale, (2.55, 0.18, 0.9), fabric, rot, (0, 0.42, 0.82)),
            self._obj("cube", f"{name} Left Arm", loc, scale, (0.18, 0.95, 0.72), fabric, rot, (-1.33, 0, 0.62)),
            self._obj("cube", f"{name} Right Arm", loc, scale, (0.18, 0.95, 0.72), fabric, rot, (1.33, 0, 0.62)),
            self._obj("cube", f"{name} Left Cushion", loc, scale, (1.15, 0.78, 0.14), fabric, rot, (-0.62, -0.08, 0.58)),
            self._obj("cube", f"{name} Right Cushion", loc, scale, (1.15, 0.78, 0.14), fabric, rot, (0.62, -0.08, 0.58)),
        ]

    def _table(
        self, name: str, loc: Vector3, scale: Vector3, rot: Vector3, material: MaterialSpec
    ) -> list[SceneObjectSpec]:
        wood = self._material_or(material, "Natural Table Wood", (0.48, 0.31, 0.16, 1.0), 0.42)
        metal = MaterialSpec("Dark Table Metal", (0.03, 0.03, 0.03, 1.0), 0.35, 0.2)
        return [
            self._obj("cube", f"{name} Top", loc, scale, (1.8, 1.0, 0.12), wood, rot, (0, 0, 0.74)),
            self._obj("cylinder", f"{name} Left Front Leg", loc, scale, (0.07, 0.07, 0.75), metal, rot, (-0.72, -0.38, 0.35)),
            self._obj("cylinder", f"{name} Right Front Leg", loc, scale, (0.07, 0.07, 0.75), metal, rot, (0.72, -0.38, 0.35)),
            self._obj("cylinder", f"{name} Left Rear Leg", loc, scale, (0.07, 0.07, 0.75), metal, rot, (-0.72, 0.38, 0.35)),
            self._obj("cylinder", f"{name} Right Rear Leg", loc, scale, (0.07, 0.07, 0.75), metal, rot, (0.72, 0.38, 0.35)),
        ]

    def _bed(
        self, name: str, loc: Vector3, scale: Vector3, rot: Vector3, material: MaterialSpec
    ) -> list[SceneObjectSpec]:
        linen = self._material_or(material, "Warm Linen", (0.88, 0.84, 0.76, 1.0), 0.76)
        wood = MaterialSpec("Low Walnut Frame", (0.33, 0.18, 0.09, 1.0), 0.45)
        return [
            self._obj("cube", f"{name} Frame", loc, scale, (2.4, 1.55, 0.28), wood, rot, (0, 0, 0.25)),
            self._obj("cube", f"{name} Mattress", loc, scale, (2.25, 1.42, 0.22), linen, rot, (0, 0, 0.48)),
            self._obj("cube", f"{name} Pillow Left", loc, scale, (0.62, 0.34, 0.14), linen, rot, (-0.45, 0.47, 0.66)),
            self._obj("cube", f"{name} Pillow Right", loc, scale, (0.62, 0.34, 0.14), linen, rot, (0.45, 0.47, 0.66)),
        ]

    def _plant(
        self, name: str, loc: Vector3, scale: Vector3, rot: Vector3, material: MaterialSpec
    ) -> list[SceneObjectSpec]:
        pot = MaterialSpec("Terracotta", (0.50, 0.19, 0.08, 1.0), 0.65)
        leaf = self._material_or(material, "Layered Plant Green", (0.06, 0.33, 0.13, 1.0), 0.58)
        return [
            self._obj("cylinder", f"{name} Pot", loc, scale, (0.34, 0.34, 0.48), pot, rot, (0, 0, 0.24)),
            self._obj("sphere", f"{name} Lower Leaves", loc, scale, (0.72, 0.62, 0.36), leaf, rot, (0, 0, 0.78)),
            self._obj("sphere", f"{name} Upper Leaves", loc, scale, (0.52, 0.50, 0.36), leaf, rot, (0.08, -0.06, 1.05)),
        ]

    def _lamp(
        self, name: str, loc: Vector3, scale: Vector3, rot: Vector3, material: MaterialSpec
    ) -> list[SceneObjectSpec]:
        metal = MaterialSpec("Brushed Lamp Metal", (0.7, 0.58, 0.38, 1.0), 0.32, 0.45)
        shade = self._material_or(material, "Warm Lamp Shade", (0.95, 0.82, 0.58, 1.0), 0.7)
        return [
            self._obj("cylinder", f"{name} Stem", loc, scale, (0.06, 0.06, 1.15), metal, rot, (0, 0, 0.65)),
            self._obj("cylinder", f"{name} Base", loc, scale, (0.35, 0.35, 0.08), metal, rot, (0, 0, 0.06)),
            self._obj("cone", f"{name} Shade", loc, scale, (0.48, 0.48, 0.42), shade, rot, (0, 0, 1.32)),
        ]

    def _window(
        self, name: str, loc: Vector3, scale: Vector3, rot: Vector3, material: MaterialSpec
    ) -> list[SceneObjectSpec]:
        glass = self._material_or(material, "Soft Blue Glass", (0.58, 0.76, 0.92, 0.45), 0.08)
        trim = MaterialSpec("Painted Window Trim", (0.92, 0.90, 0.84, 1.0), 0.55)
        return [
            self._obj("cube", f"{name} Glass", loc, scale, (1.3, 0.04, 0.9), glass, rot, (0, 0, 1.55)),
            self._obj("cube", f"{name} Top Trim", loc, scale, (1.45, 0.08, 0.08), trim, rot, (0, 0, 2.03)),
            self._obj("cube", f"{name} Bottom Trim", loc, scale, (1.45, 0.08, 0.08), trim, rot, (0, 0, 1.07)),
            self._obj("cube", f"{name} Left Trim", loc, scale, (0.08, 0.08, 1.05), trim, rot, (-0.72, 0, 1.55)),
            self._obj("cube", f"{name} Right Trim", loc, scale, (0.08, 0.08, 1.05), trim, rot, (0.72, 0, 1.55)),
        ]

    def _shelf(
        self, name: str, loc: Vector3, scale: Vector3, rot: Vector3, material: MaterialSpec
    ) -> list[SceneObjectSpec]:
        wood = self._material_or(material, "Oak Shelf", (0.50, 0.34, 0.18, 1.0), 0.48)
        return [
            self._obj("cube", f"{name} Left Side", loc, scale, (0.10, 0.35, 1.7), wood, rot, (-0.75, 0, 0.85)),
            self._obj("cube", f"{name} Right Side", loc, scale, (0.10, 0.35, 1.7), wood, rot, (0.75, 0, 0.85)),
            self._obj("cube", f"{name} Bottom Shelf", loc, scale, (1.6, 0.35, 0.09), wood, rot, (0, 0, 0.28)),
            self._obj("cube", f"{name} Middle Shelf", loc, scale, (1.6, 0.35, 0.09), wood, rot, (0, 0, 0.85)),
            self._obj("cube", f"{name} Top Shelf", loc, scale, (1.6, 0.35, 0.09), wood, rot, (0, 0, 1.42)),
        ]

    def _rug(
        self, name: str, loc: Vector3, scale: Vector3, rot: Vector3, material: MaterialSpec
    ) -> list[SceneObjectSpec]:
        textile = self._material_or(material, "Woven Rug", (0.60, 0.18, 0.15, 1.0), 0.95)
        return [
            self._obj("cube", name, loc, scale, (2.7, 1.8, 0.025), textile, rot, (0, 0, 0.025)),
        ]

    def _obj(
        self,
        kind: str,
        name: str,
        base: Vector3,
        scene_scale: Vector3,
        local_scale: Vector3,
        material: MaterialSpec,
        rotation_euler: Vector3,
        offset: Vector3,
    ) -> SceneObjectSpec:
        return SceneObjectSpec(
            kind=kind,
            name=name,
            location=(
                base[0] + offset[0] * scene_scale[0],
                base[1] + offset[1] * scene_scale[1],
                base[2] + offset[2] * scene_scale[2],
            ),
            scale=(
                local_scale[0] * scene_scale[0],
                local_scale[1] * scene_scale[1],
                local_scale[2] * scene_scale[2],
            ),
            material=material,
            rotation_euler=rotation_euler,
        )

    def _material_or(
        self,
        material: MaterialSpec,
        name: str,
        color: tuple[float, float, float, float],
        roughness: float,
    ) -> MaterialSpec:
        if material.name != "AI Material":
            return material

        return MaterialSpec(name=name, color=color, roughness=roughness)
