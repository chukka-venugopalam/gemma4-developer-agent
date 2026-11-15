from __future__ import annotations

import json
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path
from io import BytesIO

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from analyze_task_corpus import (  # noqa: E402
    analyze, patch_file_paths, patch_stats, extract_hunks_for_file, symbols_overlapping_hunks
)


class TaskAnalysisTests(unittest.TestCase):
    def test_patch_paths_and_line_counts(self):
        patch = """diff --git a/pkg/mod.py b/pkg/mod.py
--- a/pkg/mod.py
+++ b/pkg/mod.py
@@ -1,2 +1,3 @@
-old()
+new()
+extra()
"""
        self.assertEqual(patch_file_paths(patch), ["pkg/mod.py"])
        stats = patch_stats(patch)
        self.assertEqual(stats["file_count"], 1)
        self.assertEqual(stats["added"], 2)
        self.assertEqual(stats["deleted"], 1)

    def test_unified_patch_fallback(self):
        patch = "--- a/file.py\n+++ b/file.py\n@@ -2 +2 @@\n-old\n+new\n"
        self.assertEqual(patch_file_paths(patch), ["file.py"])

    def test_hunk_to_ast_symbol(self):
        source = "def first():\n    return 1\n\ndef second():\n    return 2\n"
        symbols = symbols_overlapping_hunks(source, [(4, 2)])
        self.assertEqual(symbols, ["FunctionDef:second"])

    def test_hunk_extraction_for_target(self):
        patch = "--- a/a.py\n+++ b/a.py\n@@ -1,2 +1,3 @@\n+x\n--- a/b.py\n+++ b/b.py\n@@ -4 +4 @@\n-y\n"
        self.assertEqual(extract_hunks_for_file(patch, "a.py"), [(1, 2)])

    def test_runtime_preflight_notebook_is_valid_and_code_cells_compile(self):
        notebook_path = ROOT / "notebooks/mission12-current-runtime-preflight/Gemma4_Runtime_Evidence_Gate.ipynb"
        notebook = json.loads(notebook_path.read_text(encoding="utf-8"))
        self.assertEqual(notebook.get("nbformat"), 4)
        code_cells = [cell for cell in notebook["cells"] if cell.get("cell_type") == "code"]
        self.assertGreaterEqual(len(code_cells), 5)
        for index, cell in enumerate(code_cells):
            source = "".join(cell.get("source", []))
            compile(source, f"{notebook_path}:cell{index}", "exec")
            self.assertEqual(cell.get("outputs", []), [])

    def test_end_to_end_analysis_writes_outputs_from_task_and_snapshot(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            snapshots = root / "snapshots"
            snapshots.mkdir()
            tasks_path = root / "tasks.jsonl"
            output_dir = root / "out"

            source_path = "fastapi/dependencies/utils.py"
            source = (
                "def get_dependant(value):\n"
                "    return value\n\n"
                "def caller():\n"
                "    return get_dependant(1)\n"
            ).encode()
            archive_path = snapshots / "fastapi_1.tgz"
            with tarfile.open(archive_path, "w:gz") as archive:
                info = tarfile.TarInfo(name=f"repo/{source_path}")
                info.size = len(source)
                archive.addfile(info, BytesIO(source))

            patch = (
                "--- a/fastapi/dependencies/utils.py\n"
                "+++ b/fastapi/dependencies/utils.py\n"
                "@@ -1,2 +1,2 @@\n"
                "-    return value\n"
                "+    return value + 1\n"
            )
            task = {
                "instance_id": "fastapi_1",
                "repo": "fastapi/fastapi",
                "base_commit": "abc123",
                "problem_statement": "Change target behavior",
                "hints_text": "",
                "patch": patch,
                "test_patch": "--- a/tests/test_example.py\n+++ b/tests/test_example.py\n@@ -1 +1 @@\n-old\n+new\n",
            }
            tasks_path.write_text(json.dumps(task) + "\n", encoding="utf-8")

            summary = analyze(
                tasks_path, snapshots, output_dir, caller_task_ids=["fastapi_1"]
            )

            self.assertEqual(summary["task_count"], 1)
            self.assertEqual(summary["dependency_utils_tasks"], 1)
            self.assertEqual(summary["dependency_snapshot_unresolved"], [])
            self.assertEqual(summary["caller_relationship_rows"], 1)
            self.assertTrue((output_dir / "task_anatomy.csv").is_file())
            self.assertTrue((output_dir / "fastapi_dependency_call_sites.csv").is_file())
            caller_csv = (output_dir / "fastapi_dependency_call_sites.csv").read_text()
            self.assertIn("caller,target,", caller_csv)
            self.assertIn("caller,get_dependant", caller_csv)


if __name__ == "__main__":
    unittest.main()
