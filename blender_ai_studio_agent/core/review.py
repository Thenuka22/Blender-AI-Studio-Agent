from __future__ import annotations

from .beautifier import ScenePlanBeautifier
from .models import ScenePlan


class ScenePlanReviewer:
    """Validates generated plans before Blender executes them."""

    def __init__(self, beautifier: ScenePlanBeautifier | None = None) -> None:
        self._beautifier = beautifier or ScenePlanBeautifier()

    def review(self, plan: ScenePlan) -> ScenePlan:
        if not plan.objects:
            raise ValueError("Ollama returned a scene plan with no objects.")

        reviewed = ScenePlan(
            prompt=plan.prompt,
            summary=plan.summary or "Reviewed AI scene plan.",
            objects=plan.objects,
            lights=plan.lights,
            camera=plan.camera,
            render_resolution=plan.render_resolution,
            save_filename=plan.save_filename,
        )
        return self._beautifier.beautify(reviewed)
