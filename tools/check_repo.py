#!/usr/bin/env python3
"""Check the canonical payload, archived candidate hashes, and high-confidence secrets."""
from __future__ import annotations

import csv
import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from validate_submission import validate  # noqa: E402

MANIFEST = ROOT / "research" / "submission_archives" / "manifest.csv"
ARTIFACT_MANIFEST = ROOT / "research" / "artifact_manifest.csv"
SECRET_PATTERNS = [
    ("Google API key", re.compile(r"AIza[0-9A-Za-z_-]{35}")),
    ("GitHub token", re.compile(r"(?:ghp_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{60,})")),
    ("Private key", re.compile(r"-----BEGIN (?:RSA |OPENSSH |EC |DSA )?PRIVATE KEY-----")),
    ("Kaggle token assignment", re.compile(r"(?i)KAGGLE_API_TOKEN\s*[:=]\s*[\"']?[A-Za-z0-9_=-]{24,}")),
]
SKIP_PARTS = {".git", ".venv", "venv", "__pycache__", ".pytest_cache", "dist"}
BINARY_SUFFIXES = {".zip", ".png", ".jpg", ".jpeg", ".webp", ".pdf", ".safetensors", ".ipynb"}


def check_manifest() -> int:
    if not MANIFEST.is_file():
        raise ValueError("missing research/submission_archives/manifest.csv")
    with MANIFEST.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:
        rel = row.get("archive", "")
        path = (ROOT / rel).resolve()
        if ROOT.resolve() not in path.parents:
            raise ValueError(f"manifest path escapes repository: {rel}")
        if not path.is_file():
            raise ValueError(f"manifest archive missing: {rel}")
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != row.get("sha256"):
            raise ValueError(f"hash mismatch for {rel}: expected {row.get('sha256')}, got {actual}")
    return len(rows)


def check_artifact_manifest() -> int:
    if not ARTIFACT_MANIFEST.is_file():
        raise ValueError("missing research/artifact_manifest.csv")
    with ARTIFACT_MANIFEST.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:
        rel = row.get("path", "")
        path = (ROOT / rel).resolve()
        if ROOT.resolve() not in path.parents:
            raise ValueError(f"artifact manifest path escapes repository: {rel}")
        if not path.is_file():
            raise ValueError(f"artifact manifest file missing: {rel}")
        actual_bytes = path.stat().st_size
        if str(actual_bytes) != str(row.get("bytes", "")):
            raise ValueError(f"artifact size mismatch for {rel}: expected {row.get('bytes')}, got {actual_bytes}")
        actual_hash = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual_hash != row.get("sha256"):
            raise ValueError(f"artifact hash mismatch for {rel}: expected {row.get('sha256')}, got {actual_hash}")
    return len(rows)


def scan_secrets() -> list[str]:
    hits: list[str] = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or any(part in SKIP_PARTS for part in path.parts):
            continue
        if path.suffix.lower() in BINARY_SUFFIXES:
            continue
        try:
            content = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for label, pattern in SECRET_PATTERNS:
            if pattern.search(content):
                hits.append(f"{path.relative_to(ROOT)}: possible {label}")
    return hits


def main() -> int:
    try:
        notes = validate()
        for note in notes:
            print(f"PASS: canonical submission: {note}")
        count = check_manifest()
        print(f"PASS: submission archive manifest hashes ({count} records)")
        artifact_count = check_artifact_manifest()
        print(f"PASS: research artifact manifest hashes ({artifact_count} records)")
        hits = scan_secrets()
        if hits:
            print("WARN: possible secret patterns found; review before publishing:")
            for hit in hits:
                print(f"  {hit}")
            return 2
    except Exception as exc:
        print(f"REPOSITORY CHECK: FAIL\n{type(exc).__name__}: {exc}")
        return 1
    print("PASS: no configured high-confidence secret patterns detected")
    print("REPOSITORY CHECK: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
