from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

SUPPORTED_EXTENSIONS = {
    ".dwg",
    ".dxf",
    ".pdf",
    ".png",
    ".jpg",
    ".jpeg",
    ".tif",
    ".tiff",
}

CATEGORY_RULES = {
    "architecture": ["arch", "арх", "plan", "план", "floor", "фасад"],
    "electrical": ["elect", "элект", "power", "lighting", "свет"],
    "plumbing": ["plumb", "вод", "канал", "hvac", "вент"],
    "structure": ["struct", "констр", "beam", "column", "каркас"],
    "site": ["site", "genplan", "генплан", "ландшафт"],
}


@dataclass(frozen=True)
class Drawing:
    path: Path
    category: str


def detect_category(file_name: str) -> str:
    normalized = file_name.lower()
    for category, keywords in CATEGORY_RULES.items():
        if any(keyword in normalized for keyword in keywords):
            return category
    return "other"


def iter_drawings(input_dir: Path) -> Iterable[Drawing]:
    for path in sorted(input_dir.rglob("*")):
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS:
            yield Drawing(path=path, category=detect_category(path.name))


def build_project(input_dir: Path, output_dir: Path, project_name: str) -> tuple[Path, Path]:
    drawings = list(iter_drawings(input_dir))
    output_dir.mkdir(parents=True, exist_ok=True)

    manifest = {
        "project_name": project_name,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "source_directory": str(input_dir.resolve()),
        "drawings_total": len(drawings),
        "categories": {},
        "drawings": [],
    }

    for drawing in drawings:
        manifest["categories"].setdefault(drawing.category, 0)
        manifest["categories"][drawing.category] += 1
        manifest["drawings"].append(
            {
                "file": str(drawing.path.relative_to(input_dir)),
                "category": drawing.category,
                "extension": drawing.path.suffix.lower(),
            }
        )

    manifest_path = output_dir / "project_manifest.json"
    summary_path = output_dir / "PROJECT_SUMMARY.md"

    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = [
        f"# {project_name}",
        "",
        f"Всего чертежей: **{manifest['drawings_total']}**",
        "",
        "## Категории",
    ]
    for category, count in sorted(manifest["categories"].items()):
        lines.append(f"- {category}: {count}")

    lines.extend(["", "## Файлы"])
    for item in manifest["drawings"]:
        lines.append(f"- `{item['file']}` → {item['category']}")

    summary_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return manifest_path, summary_path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Создать проект из чертежей")
    parser.add_argument("--input", required=True, type=Path, help="Папка с исходными чертежами")
    parser.add_argument("--output", required=True, type=Path, help="Папка для результатов")
    parser.add_argument("--name", required=True, help="Название проекта")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if not args.input.exists() or not args.input.is_dir():
        raise SystemExit(f"Папка не найдена: {args.input}")

    manifest_path, summary_path = build_project(args.input, args.output, args.name)
    print(f"Создано: {manifest_path}")
    print(f"Создано: {summary_path}")


if __name__ == "__main__":
    main()
