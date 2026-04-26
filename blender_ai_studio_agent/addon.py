import bpy

from .operators.generate_scene import (
    BLENDERAI_OT_generate_scene,
    BLENDERAI_OT_render_preview,
    BLENDERAI_OT_save_scene,
)
from .properties import BlenderAIStudioSettings
from .ui.panel import BLENDERAI_PT_studio_panel


CLASSES = (
    BlenderAIStudioSettings,
    BLENDERAI_OT_generate_scene,
    BLENDERAI_OT_render_preview,
    BLENDERAI_OT_save_scene,
    BLENDERAI_PT_studio_panel,
)


def register() -> None:
    for cls in CLASSES:
        bpy.utils.register_class(cls)

    bpy.types.Scene.blender_ai_studio = bpy.props.PointerProperty(
        type=BlenderAIStudioSettings
    )


def unregister() -> None:
    if hasattr(bpy.types.Scene, "blender_ai_studio"):
        del bpy.types.Scene.blender_ai_studio

    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)

