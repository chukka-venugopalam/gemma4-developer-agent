import hashlib
import subprocess
import sys
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from validate_submission import load_yaml, validate  # noqa: E402

BASELINE_ARCHIVE = ROOT / "research/submission_archives/historical/baseline-0.20-original-payload.zip"


class SubmissionTests(unittest.TestCase):
    def test_static_validator(self):
        notes = validate()
        self.assertTrue(any(note.startswith("Model:") for note in notes))
        self.assertTrue(any("exact original 0.20 baseline" in note for note in notes))

    def test_canonical_source_matches_archived_baseline_payload(self):
        with zipfile.ZipFile(BASELINE_ARCHIVE) as archive:
            for name in archive.namelist():
                self.assertEqual((ROOT / "submission" / name).read_bytes(), archive.read(name), name)

    def test_canonical_agent_declares_six_baseline_tools(self):
        agent = load_yaml(ROOT / "submission" / "agent.yaml")
        self.assertEqual(
            set(agent["tools"]),
            {"run_command", "read_file", "edit_file", "write_file", "get_status", "submit_patch"},
        )

    def test_build_has_root_agent_and_four_files(self):
        with self.subTest("build temporary archive"):
            import tempfile
            with tempfile.TemporaryDirectory() as tmp:
                output = Path(tmp) / "submission.zip"
                result = subprocess.run(
                    [sys.executable, str(ROOT / "tools" / "build_submission.py"), "--output", str(output)],
                    cwd=ROOT, capture_output=True, text=True,
                )
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                with zipfile.ZipFile(output) as archive:
                    self.assertIsNone(archive.testzip())
                    self.assertEqual(set(archive.namelist()), {
                        "agent.yaml", "eval_config.yaml", "configs/sampling.yaml", "prompts/system.md"
                    })

    def test_build_is_reproducible(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            first, second = Path(tmp) / "one.zip", Path(tmp) / "two.zip"
            for output in (first, second):
                result = subprocess.run(
                    [sys.executable, str(ROOT / "tools" / "build_submission.py"), "--output", str(output)],
                    cwd=ROOT, capture_output=True, text=True,
                )
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(hashlib.sha256(first.read_bytes()).hexdigest(), hashlib.sha256(second.read_bytes()).hexdigest())


if __name__ == "__main__":
    unittest.main()
