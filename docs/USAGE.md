# Usage

## Install The Add-On

Package the add-on:

```powershell
py scripts/package_addon.py
```

Install the generated file in Blender:

```text
dist/blender_ai_studio_agent.zip
```

Blender only needs the add-on package. Server dependencies are installed outside Blender.

## Run The Server

Create and install the server environment:

```powershell
py -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements-ai.txt
```

Start the server:

```powershell
.\.venv\Scripts\python -m uvicorn server.main:app --host 127.0.0.1 --port 8765
```

Health check:

```powershell
curl http://127.0.0.1:8765/health
```

## Local Ollama

```powershell
ollama pull gemma3:4b
ollama serve
```

Use these values in Blender:

```text
AI Server URL: http://127.0.0.1:8765
Ollama Model: ollama_chat/gemma3:4b
Ollama API Base: http://localhost:11434
```

## Ollama Cloud

Set `.env`:

```text
OLLAMA_API_BASE=https://ollama.com/api
OLLAMA_MODEL=<your-cloud-model>
OLLAMA_API_KEY=<your-ollama-api-key>
AI_SERVER_URL=http://127.0.0.1:8765
PYTHONUTF8=1
```

Use these values in Blender:

```text
AI Server URL: http://127.0.0.1:8765
Ollama Model: <your-cloud-model>
Ollama API Base: https://ollama.com/api
```

## CLI Test

```powershell
py -m blender_ai_studio_agent.cli `
  --server-url http://127.0.0.1:8765 `
  --model ollama_chat/gemma3:4b `
  "small office with desk, laptop, plants, and warm light"
```

## Presets

The scene planner supports:

```text
chair, sofa, table, bed, plant, lamp, window, shelf, rug
```

Example:

```json
{ "preset": "chair", "count": 3, "name": "Dining Chair", "location": [0, -1, 0] }
```

After the JSON is parsed, the add-on adds scene polish such as bevels, smoothing,
room details, lighting improvements, object spacing, and camera framing.
