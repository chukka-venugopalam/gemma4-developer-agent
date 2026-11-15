#!/usr/bin/env python3
"""Build a deterministic Kaggle submission ZIP from canonical submission/."""
from __future__ import annotations

import argparse
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "submission"
DEFAULT_OUT = ROOT / "dist" / "submission.zip"
sys.path.insert(0, str(ROOT / "tools"))
from validate_submission import validate  # noqa: E402

FIXED_ZIP_TIME = (2026, 1, 1, 0, 0, 0)


def build(output: Path, source: Path = SRC) -> Path:
    validate(source)
    output = output.expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    files = sorted(p for p in source.rglob("*") if p.is_file())
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in files:
            relative = path.relative_to(source).as_posix()
            info = zipfile.ZipInfo(relative, date_time=FIXED_ZIP_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            info.create_system = 3
            archive.writestr(info, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    with zipfile.ZipFile(output) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("ZIP integrity test failed")
        names = archive.namelist()
        if "agent.yaml" not in names or any(name.startswith("submission/") for name in names):
            raise RuntimeError("Submission archive root layout is invalid")
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--source", type=Path, default=SRC)
    args = parser.parse_args()
    try:
        out = build(args.output, args.source.resolve())
    except Exception as exc:
        print(f"BUILD: FAIL\n{type(exc).__name__}: {exc}")
        return 1
    print(f"BUILD: PASS\nArchive: {out}\nBytes: {out.stat().st_size}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
