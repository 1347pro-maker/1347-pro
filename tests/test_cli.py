import json
import tempfile
import unittest
from pathlib import Path

from src.blueprint_project.cli import build_project, detect_category


class BlueprintProjectTests(unittest.TestCase):
    def test_detect_category(self):
        self.assertEqual(detect_category("АРХ_план_1.dwg"), "architecture")
        self.assertEqual(detect_category("electric_lighting.pdf"), "electrical")
        self.assertEqual(detect_category("unknown_file.png"), "other")

    def test_build_project_outputs_files(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_dir = root / "drawings"
            output_dir = root / "out"
            input_dir.mkdir()

            (input_dir / "arch_floor_01.dwg").write_text("x", encoding="utf-8")
            (input_dir / "elect_panel.pdf").write_text("x", encoding="utf-8")
            (input_dir / "note.txt").write_text("skip", encoding="utf-8")

            manifest_path, summary_path = build_project(input_dir, output_dir, "Test Project")

            self.assertTrue(manifest_path.exists())
            self.assertTrue(summary_path.exists())

            data = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(data["drawings_total"], 2)
            self.assertEqual(data["categories"]["architecture"], 1)
            self.assertEqual(data["categories"]["electrical"], 1)


if __name__ == "__main__":
    unittest.main()
