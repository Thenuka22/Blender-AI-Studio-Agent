from __future__ import annotations

import argparse
import zipfile
from pathlib import Path


class AddonPackager:
    def __init__(self, project_root: Path) -> None:
        self._project_root = project_root
        self._package_dir = project_root / "blender_ai_studio_agent"

    def package(self, output_path: Path) -> Path:
        if output_path.exists():
            output_path.unlink()

        output_path.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as archive:
            for path in self._package_dir.rglob("*"):
                if self._should_skip(path):
                    continue

                archive.write(path, path.relative_to(self._project_root))

        return output_path

    def _should_skip(self, path: Path) -> bool:
        return "__pycache__" in path.parts or path.suffix in {".pyc", ".pyo"}


def main() -> int:
    parser = argparse.ArgumentParser(description="Package the Blender add-on as a zip file.")
    parser.add_argument(
        "--output",
        default="dist/blender_ai_studio_agent.zip",
        help="Output zip path.",
    )
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parents[1]
    output_path = (project_root / args.output).resolve()

    packaged = AddonPackager(project_root).package(output_path)
    print(packaged)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
