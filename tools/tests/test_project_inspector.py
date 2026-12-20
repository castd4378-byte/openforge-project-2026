import tempfile
import unittest
from pathlib import Path

from tools.project_inspector import inspect_project


class ProjectInspectorTests(unittest.TestCase):

    def test_counts_files(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "main.py").write_text("print('hello')")
            (root / "image.png").write_bytes(b"image")

            report = inspect_project(root)

            self.assertEqual(report["total_files"], 2)

    def test_detects_asset_categories(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "script.lua").write_text("-- test")
            (root / "music.mp3").write_bytes(b"audio")

            report = inspect_project(root)

            self.assertEqual(report["categories"]["Scripts"], 1)
            self.assertEqual(report["categories"]["Audio"], 1)

    def test_ignores_git_folder(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            git = root / ".git"
            git.mkdir()
            (git / "config").write_text("ignored")

            report = inspect_project(root)

            self.assertEqual(report["total_files"], 0)

    def test_detects_empty_folders(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "empty_folder").mkdir()

            report = inspect_project(root)

            self.assertIn(
                "empty_folder",
                report["empty_folders"]
            )


if __name__ == "__main__":
    unittest.main()
