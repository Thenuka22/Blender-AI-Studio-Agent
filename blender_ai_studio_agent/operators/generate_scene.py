from __future__ import annotations

import os

import bpy

from ..application.config import AgentRuntimeConfig
from ..application.scene_generation_service import SceneGenerationService
from ..core.blender_services import SceneExecutor


class BLENDERAI_OT_generate_scene(bpy.types.Operator):
    bl_idname = "blender_ai.generate_scene"
    bl_label = "Generate Scene"
    bl_description = "Generate a scene from the current prompt"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context: bpy.types.Context):
        settings = context.scene.blender_ai_studio
        prompt = settings.prompt.strip()

        if not prompt:
            self.report({"WARNING"}, "Enter a prompt before generating a scene.")
            return {"CANCELLED"}

        config = AgentRuntimeConfig(
            server_url=settings.server_url.strip() or "http://127.0.0.1:8765",
            ollama_model=settings.ollama_model.strip() or "ollama_chat/gemma3:4b",
            ollama_api_base=settings.ollama_api_base.strip() or "http://localhost:11434",
        )
        try:
            result = SceneGenerationService().generate_plan(prompt, config)
            SceneExecutor(clear_scene=True).execute(result.plan)
        except Exception as exc:
            settings.plan_log = f"Generation failed: {exc}"
            self.report({"ERROR"}, f"Generation failed: {exc}")
            return {"CANCELLED"}

        settings.plan_log = result.log + "\nExecution Agent created Blender objects."

        self.report({"INFO"}, "AI scene generated.")
        return {"FINISHED"}


class BLENDERAI_OT_render_preview(bpy.types.Operator):
    bl_idname = "blender_ai.render_preview"
    bl_label = "Render Preview"
    bl_description = "Start a Blender render preview"

    def execute(self, context: bpy.types.Context):
        bpy.ops.render.render("INVOKE_DEFAULT")
        return {"FINISHED"}


class BLENDERAI_OT_save_scene(bpy.types.Operator):
    bl_idname = "blender_ai.save_scene"
    bl_label = "Save Scene"
    bl_description = "Save the generated Blender scene"

    def execute(self, context: bpy.types.Context):
        settings = context.scene.blender_ai_studio
        filepath = self._resolved_path(settings.save_path)

        bpy.ops.wm.save_as_mainfile(filepath=filepath)
        self.report({"INFO"}, f"Scene saved to {filepath}")
        return {"FINISHED"}

    def _resolved_path(self, configured_path: str) -> str:
        if configured_path.strip():
            return bpy.path.abspath(configured_path)

        blend_dir = bpy.path.abspath("//")
        if not blend_dir or blend_dir == "//":
            blend_dir = os.path.expanduser("~")

        return os.path.join(blend_dir, "ai_studio_scene.blend")
