# Contributing

Thanks for improving Blender AI Studio Agent.

## Local Checks

```powershell
py -m compileall blender_ai_studio_agent server tests scripts
py -m unittest discover -s tests
```

Optional linting:

```powershell
py -m pip install -e ".[dev]"
py -m ruff check .
```

## Guidelines

- Keep Blender API usage inside Blender-facing services, UI, or operators.
- Keep server dependencies outside Blender.
- Do not commit `.env`, API keys, generated `.blend` files, virtual environments, or packaged zip files.
- Add tests for pure Python parsing, server payloads, presets, and scene-plan transformations.
