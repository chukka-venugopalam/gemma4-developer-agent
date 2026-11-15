from __future__ import annotations

import hashlib
import subprocess
import sys
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class SubmissionToolTests(unittest.TestCase):
    def run_tool(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, *args], cwd=ROOT, text=True, capture_output=True)

    def test_static_validation_passes_and_disclaims_official_run(self):
        result = self.run_tool("tools/validate_submission.py")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("STATIC VALIDATION: PASS", result.stdout)
        self.assertIn("Not tested: official Kaggle compiler", result.stdout)

    def test_repository_manifest_and_secret_scan(self):
        result = self.run_tool("tools/check_repo.py")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("REPOSITORY CHECK: PASS", result.stdout)

    def test_research_artifact_manifest_hashes(self):
        result = self.run_tool("tools/check_repo.py")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("research artifact manifest hashes", result.stdout)

    def test_canonical_source_matches_archived_baseline_payload(self):
        archive_path = ROOT / "research/submission_archives/historical/baseline-0.20-original-payload.zip"
        source_dir = ROOT / "submission"
        expected_hash = "be1aa4472ac81dcf801d459743d2ec774a5e03153959129ba96913eec0895747"

        digest = hashlib.sha256(archive_path.read_bytes()).hexdigest()
        self.assertEqual(digest, expected_hash)

        with zipfile.ZipFile(archive_path) as archive:
            archived_names = sorted(archive.namelist())
            source_names = sorted(
                p.relative_to(source_dir).as_posix()
                for p in source_dir.rglob("*") if p.is_file()
            )
            self.assertEqual(archived_names, source_names)
            for name in archived_names:
                self.assertEqual(archive.read(name), (source_dir / name).read_bytes(), name)


if __name__ == "__main__":
    unittest.main()
