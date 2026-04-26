bl_info = {
    "name": "Blender AI Studio Agent",
    "author": "Induwara Kannangara",
    "version": (0, 1, 0),
    "blender": (3, 0, 0),
    "location": "View3D > Sidebar > AI Studio",
    "description": "Generate Blender scenes from natural language prompts using Ollama.",
    "category": "3D View",
}

def register() -> None:
    from .addon import register as register_addon

    register_addon()


def unregister() -> None:
    from .addon import unregister as unregister_addon

    unregister_addon()
