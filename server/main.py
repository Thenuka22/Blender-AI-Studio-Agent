from __future__ import annotations

from fastapi import FastAPI

from .env import load_project_env
from .models import ScenePlanRequest, ScenePlanResponse
from .services import ScenePlanServerService


load_project_env()

app = FastAPI(
    title="Blender AI Studio Agent Server",
    version="0.1.0",
    description="Runs local Ollama scene planning outside Blender.",
)
service = ScenePlanServerService()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/v1/scene-plan", response_model=ScenePlanResponse)
def create_scene_plan(request: ScenePlanRequest) -> ScenePlanResponse:
    return service.generate(request)
