# Architecture

The project is split into two processes.

## Blender Add-On

Blender handles:

- UI controls in the 3D View sidebar
- Prompt and server configuration
- HTTP requests to the AI server
- Scene execution using Blender's Python API
- Materials, mesh primitives, lights, camera, render settings, and save actions

The add-on uses only Python standard-library modules plus Blender's `bpy` API.

## AI Server

The FastAPI server handles:

- Loading local `.env` configuration
- Calling Ollama's chat API
- Parsing Ollama's JSON response into a `ScenePlan`
- Returning the plan to Blender

```text
Blender UI
  -> POST /v1/scene-plan
  -> FastAPI server
  -> Ollama /api/chat
  -> ScenePlan JSON
  -> Blender SceneExecutor
```

## Scene Plans

Scene plans contain:

- `objects`: primitive objects, reusable presets, or explicit asset imports
- `lights`: point, area, or sun lights
- `camera`: location, rotation, and lens
- `render_resolution`
- `save_filename`

The add-on expands supported presets into Blender primitives, then applies a
beautifier pass for spacing, room details, bevels, smoother shading, warmer
lighting, and better camera framing.

## Assets

The project can import real assets when a plan contains:

```json
{ "kind": "asset", "asset_path": "//assets/example.glb" }
```

Supported asset formats are `.blend`, `.fbx`, `.glb`, and `.gltf`.
