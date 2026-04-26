from __future__ import annotations

from dataclasses import dataclass

from ..core.models import AgentLog, ScenePlan
from ..core.review import ScenePlanReviewer
from .config import AgentRuntimeConfig
from .planner_factory import ScenePlannerFactory


@dataclass(frozen=True)
class SceneGenerationResult:
    plan: ScenePlan
    log: str


class SceneGenerationService:
    def __init__(
        self,
        planner_factory: ScenePlannerFactory | None = None,
        reviewer: ScenePlanReviewer | None = None,
    ) -> None:
        self._planner_factory = planner_factory or ScenePlannerFactory()
        self._reviewer = reviewer or ScenePlanReviewer()

    def generate_plan(self, prompt: str, config: AgentRuntimeConfig) -> SceneGenerationResult:
        planner = self._planner_factory.create(config)
        plan = planner.plan(prompt)
        reviewed_plan = self._reviewer.review(plan)

        log = AgentLog()
        log.add("Backend: Ollama AI Server")
        log.add(f"Model: {config.ollama_model}")
        log.add("Scene Planner completed.")
        log.add_plan(reviewed_plan)
        log.add("Review Agent validated the plan.")

        return SceneGenerationResult(plan=reviewed_plan, log=log.as_text())
