import bpy


class BlenderAIStudioSettings(bpy.types.PropertyGroup):
    prompt: bpy.props.StringProperty(
        name="Prompt",
        description="Describe the 3D scene to generate",
        default="Minimal modern room with a desk, laptop, warm lighting",
        maxlen=2048,
    )

    server_url: bpy.props.StringProperty(
        name="AI Server URL",
        description="Local FastAPI server URL",
        default="http://127.0.0.1:8765",
        maxlen=256,
    )

    ollama_model: bpy.props.StringProperty(
        name="Ollama Model",
        description="Ollama model, e.g. ollama_chat/gemma3:4b or gemma3:4b",
        default="ollama_chat/gemma3:4b",
        maxlen=128,
    )

    ollama_api_base: bpy.props.StringProperty(
        name="Ollama API Base",
        description="Ollama base URL used by the local AI server",
        default="http://localhost:11434",
        maxlen=256,
    )

    save_path: bpy.props.StringProperty(
        name="Save Path",
        description="Where to save the generated .blend file",
        default="//ai_studio_scene.blend",
        subtype="FILE_PATH",
    )

    plan_log: bpy.props.StringProperty(
        name="Agent Log",
        description="Latest planning and execution log",
        default="",
        maxlen=4096,
    )
