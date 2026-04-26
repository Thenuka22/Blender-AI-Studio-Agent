import bpy


class BLENDERAI_PT_studio_panel(bpy.types.Panel):
    bl_label = "AI Studio Agent"
    bl_idname = "BLENDERAI_PT_studio_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "AI Studio"

    def draw(self, context: bpy.types.Context) -> None:
        layout = self.layout
        settings = context.scene.blender_ai_studio

        layout.prop(settings, "prompt", text="")

        ai_box = layout.box()
        ai_box.prop(settings, "server_url")
        ai_box.prop(settings, "ollama_model")
        ai_box.prop(settings, "ollama_api_base")

        row = layout.row(align=True)
        row.operator("blender_ai.generate_scene", icon="OUTLINER_OB_LIGHT")
        row.operator("blender_ai.render_preview", icon="RENDER_STILL")

        layout.prop(settings, "save_path")
        layout.operator("blender_ai.save_scene", icon="FILE_TICK")

        if settings.plan_log:
            log_box = layout.box()
            log_box.label(text="Agent Log")
            for line in settings.plan_log.splitlines()[:8]:
                log_box.label(text=line)
