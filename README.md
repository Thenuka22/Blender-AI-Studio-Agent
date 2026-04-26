# Blender AI Studio Agent

Generate Blender scenes from natural language prompts using **Ollama**, a lightweight Blender add-on, and a separate FastAPI AI server.

Created by **Induwara Kannangara**  
GitHub: [@Thenuka22](https://github.com/Thenuka22)  
Website: [itkannagara.dev](https://itkannagara.dev)

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Blender](https://img.shields.io/badge/Blender-3.0%2B-orange)
![Ollama](https://img.shields.io/badge/Ollama-supported-black)
![License](https://img.shields.io/badge/License-MIT-green)

## &#10024; Overview

Blender AI Studio Agent lets you type a scene idea in Blender and generate a basic 3D scene automatically.

The add-on keeps Blender lightweight. AI dependencies run outside Blender in a normal Python server, then Blender receives a structured scene plan and creates:

- **Mesh objects:** primitives and furniture presets
- **Materials:** color, roughness, and metallic values
- **Lighting:** area, point, and sun lights
- **Camera:** generated camera position and lens settings
- **Scene polish:** bevels, smooth shading, room details, spacing, and framing
- **Workflow controls:** render preview and save scene buttons

## &#128247; Screenshots

<details>
<summary>📸 View Screenshots</summary>

![UI Demo](docs/screenshots/UIDemo1.png)
![UI Demo](docs/screenshots/UIDemo2.png)
![UI Demo](docs/screenshots/UIDemo3.png)
![UI Demo](docs/screenshots/UIDemo4.png)

</details>


## &#128640; Features

- **Prompt-to-scene:** generate scenes from the Blender sidebar
- **Local Ollama:** use models through `http://localhost:11434`
- **Ollama cloud:** optionally use `https://ollama.com/api`
- **Object presets:** `chair`, `sofa`, `table`, `bed`, `plant`, `lamp`, `window`, `shelf`, `rug`
- **Scene beautifier:** bevels, smooth shading, walls, rugs, trim, windows, spacing, warm lighting, camera framing
- **Asset imports:** optional `.blend`, `.fbx`, `.glb`, and `.gltf` support
- **Blender workflow:** render preview and save controls inside Blender
- **Tests:** pure Python tests for payloads, parsing, presets, and beautification

## &#129517; How It Works

```text
Blender Add-on
  -> sends prompt to local FastAPI server
  -> server calls Ollama /api/chat
  -> Ollama returns ScenePlan JSON
  -> Blender expands presets
  -> Blender beautifies and executes the scene
```

Blender does **not** install FastAPI, Uvicorn, or AI packages. Those stay in the server environment.

## &#9989; Requirements

- Blender `3.0+`
- Python `3.10+` for the server
- Ollama for local models, or an Ollama cloud API key
- Windows PowerShell commands are shown below, but the project is standard Python

## &#9889; Quick Start

Create the server environment:

```powershell
py -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements-ai.txt
```

Run local Ollama:

```powershell
ollama pull gemma3:4b
ollama serve
```

Start the FastAPI server:

```powershell
.\.venv\Scripts\python -m uvicorn server.main:app --host 127.0.0.1 --port 8765
```

Package the Blender add-on:

```powershell
py scripts/package_addon.py
```

Install this generated zip in Blender:

```text
dist/blender_ai_studio_agent.zip
```

In Blender, open:

```text
View3D > Sidebar > AI Studio
```

Use:

```text
AI Server URL: http://127.0.0.1:8765
Ollama Model: ollama_chat/gemma3:4b
Ollama API Base: http://localhost:11434
```

## &#9881; Configuration

Copy `.env.example` to `.env`:

```powershell
Copy-Item .env.example .env
```

Local Ollama example:

```text
OLLAMA_API_BASE=http://localhost:11434
OLLAMA_MODEL=ollama_chat/gemma3:4b
OLLAMA_API_KEY=
AI_SERVER_URL=http://127.0.0.1:8765
PYTHONUTF8=1
```

Ollama cloud example:

```text
OLLAMA_API_BASE=https://ollama.com/api
OLLAMA_MODEL=<your-cloud-model>
OLLAMA_API_KEY=<your-ollama-api-key>
AI_SERVER_URL=http://127.0.0.1:8765
PYTHONUTF8=1
```

`.env` is ignored by Git. Do not commit API keys.

## &#129514; CLI Test

With the server running:

```powershell
py -m blender_ai_studio_agent.cli --model ollama_chat/gemma3:4b "modern living room with 3 chairs, a sofa, plants, warm lighting"
```

## &#129513; Scene Plan Format

The AI server asks Ollama to return JSON. Common furniture should use presets:

```json
{
  "summary": "Modern dining area with three chairs.",
  "objects": [
    {
      "preset": "chair",
      "count": 3,
      "name": "Dining Chair",
      "location": [0, -1, 0],
      "scale": [1, 1, 1]
    },
    {
      "preset": "table",
      "count": 1,
      "name": "Dining Table",
      "location": [0, 0, 0],
      "scale": [1.2, 1.2, 1]
    }
  ],
  "lights": [
    {
      "type": "AREA",
      "name": "Warm Key Light",
      "location": [-2, -3, 4],
      "energy": 600,
      "size": 4
    }
  ],
  "camera": {
    "location": [4, -5, 3],
    "rotation_euler": [1.08, 0, 0.65],
    "lens": 35
  }
}
```

For real assets, use a real local path:

```json
{
  "kind": "asset",
  "name": "Hero Chair",
  "asset_path": "//assets/chair.glb",
  "location": [0, 0, 0],
  "scale": [1, 1, 1]
}
```

## &#9888; Current Limitations

- Generated scenes are still made mostly from Blender primitives and presets, so they are not production-quality models.
- Smaller models such as `gemma3:4b` may ignore counts, produce weak layouts, or return invalid JSON.
- Real asset import works only when the scene plan contains an actual local asset path.
- The beautifier improves spacing and polish, but it does not perform full collision solving or professional interior design.
- Materials are simple color/roughness/metallic values; there is no texture generation yet.
- Animation, rigging, physics, and complex geometry are not supported yet.
- Ollama or Ollama cloud must be available while generating scenes.

## &#128736; Planned Improvements

- Stronger JSON validation and automatic repair when model output is malformed
- More detailed furniture presets and style variants
- Better layout engine with collision checks and room-aware placement
- Texture and material preset library
- Asset library browser for reusable `.blend`, `.fbx`, and `.glb` objects
- Screenshot/render gallery in the README
- Scene refinement prompts such as "make it warmer" or "add more plants"
- Better wall, floor, ceiling, door, and window generation
- Smarter camera composition and focal length selection
- More Blender integration tests where possible

## &#128193; Project Structure

```text
blender_ai_studio_agent/  Blender add-on and shared scene-planning code
server/                   FastAPI server that calls Ollama
scripts/                  Packaging utility
tests/                    Pure Python tests
docs/                     Usage and architecture notes
```

## &#128269; Development Checks

```powershell
py -m compileall blender_ai_studio_agent server tests scripts
py -m unittest discover -s tests
```

## &#128196; License

MIT License. See [LICENSE](LICENSE).
