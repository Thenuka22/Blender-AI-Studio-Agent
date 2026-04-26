from __future__ import annotations

from dataclasses import dataclass, field


Color = tuple[float, float, float, float]
Vector3 = tuple[float, float, float]


@dataclass(frozen=True)
class MaterialSpec:
    name: str
    color: Color
    roughness: float = 0.5
    metallic: float = 0.0


@dataclass(frozen=True)
class SceneObjectSpec:
    kind: str
    name: str
    location: Vector3
    scale: Vector3
    material: MaterialSpec
    rotation_euler: Vector3 = (0.0, 0.0, 0.0)
    asset_path: str = ""


@dataclass(frozen=True)
class LightSpec:
    type: str
    name: str
    location: Vector3
    energy: float
    size: float = 4.0


@dataclass(frozen=True)
class CameraSpec:
    location: Vector3
    rotation_euler: Vector3
    lens: float = 35.0
    name: str = "AI Studio Camera"


@dataclass(frozen=True)
class ScenePlan:
    prompt: str
    summary: str
    objects: list[SceneObjectSpec] = field(default_factory=list)
    lights: list[LightSpec] = field(default_factory=list)
    camera: CameraSpec = field(
        default_factory=lambda: CameraSpec(
            location=(5.0, -6.0, 4.0),
            rotation_euler=(1.1, 0.0, 0.7),
        )
    )
    render_resolution: tuple[int, int] = (1280, 720)
    save_filename: str = "ai_studio_scene.blend"


class AgentLog:
    def __init__(self) -> None:
        self._lines: list[str] = []

    def add(self, message: str) -> None:
        self._lines.append(message)

    def add_plan(self, plan: ScenePlan) -> None:
        self.add(f"Prompt: {plan.prompt}")
        self.add(f"Summary: {plan.summary}")
        self.add(f"Objects: {len(plan.objects)}")
        self.add(f"Lights: {len(plan.lights)}")
        self.add(f"Camera: {plan.camera.location}")

    def as_text(self) -> str:
        return "\n".join(self._lines)
