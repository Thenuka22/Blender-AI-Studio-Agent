from __future__ import annotations

from ..ai.remote_server_planner import RemoteAIServerPlanner
from ..core.planner import ScenePlanner
from .config import AgentRuntimeConfig


class ScenePlannerFactory:
    def create(self, config: AgentRuntimeConfig) -> ScenePlanner:
        return RemoteAIServerPlanner(server_url=config.server_url, config=config)
