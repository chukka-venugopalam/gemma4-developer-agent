#!/usr/bin/env python3
"""Static validation for the canonical, score-backed 0.20 baseline payload.

This is a repository/package check only. It does not compile with Kaggle's
current evaluator, launch Gemma, or predict a hosted leaderboard score.
"""
from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
SUBMISSION = ROOT / "submission"
EXPECTED_MODEL = "gemma-4-31b-it-qat-w4a16-ct"
EXPECTED_TOOLS = {
    "run_command", "read_file", "edit_file", "write_file", "get_status", "submit_patch"
}
REQUIRED_FILES = [
    "agent.yaml",
    "eval_config.yaml",
    "configs/sampling.yaml",
    "prompts/system.md",
]


class IncludeLoader(yaml.SafeLoader):
    """Parse ADK !include tags as strings for static path validation."""


def _include_constructor(loader: IncludeLoader, node: yaml.Node) -> str:
    return loader.construct_scalar(node)


IncludeLoader.add_constructor("!include", _include_constructor)


def load_yaml(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        value = yaml.load(handle, Loader=IncludeLoader)
    if not isinstance(value, dict):
        raise ValueError(f"Expected a YAML mapping in {path}")
    return value


def validate(submission_dir: Path = SUBMISSION) -> list[str]:
    notes: list[str] = []
    missing = [rel for rel in REQUIRED_FILES if not (submission_dir / rel).is_file()]
    if missing:
        raise ValueError("Missing required submission files: " + ", ".join(missing))

    agent = load_yaml(submission_dir / "agent.yaml")
    sampling = load_yaml(submission_dir / "configs/sampling.yaml")
    evaluation_root = load_yaml(submission_dir / "eval_config.yaml")
    evaluation = evaluation_root.get("evaluation")
    if not isinstance(evaluation, dict):
        raise ValueError("eval_config.yaml must contain an 'evaluation' mapping")

    model = agent.get("model")
    if model != EXPECTED_MODEL:
        raise ValueError(f"Unexpected base model: {model!r}; expected {EXPECTED_MODEL!r}")
    notes.append(f"Model: {model}")

    tools = agent.get("tools")
    if not isinstance(tools, list) or set(tools) != EXPECTED_TOOLS:
        raise ValueError(f"Canonical baseline must declare exactly these six tools: {sorted(EXPECTED_TOOLS)}")
    notes.append("Tools: six baseline tools, exact match")

    for key, expected in {
        "instruction": "prompts/system.md",
        "generate_content_config": "configs/sampling.yaml",
    }.items():
        include = agent.get(key)
        if include != expected:
            raise ValueError(f"agent.yaml {key} must be !include {expected}; got {include!r}")
        if not (submission_dir / expected).is_file():
            raise ValueError(f"agent.yaml include target missing: {expected}")
    notes.append("YAML includes: all targets exist")

    expected_sampling = {
        "temperature": 1.0,
        "top_p": 0.95,
        "top_k": 64,
        "max_output_tokens": 8192,
    }
    for key, expected in expected_sampling.items():
        if sampling.get(key) != expected:
            raise ValueError(f"Sampling {key} must be {expected!r}; got {sampling.get(key)!r}")
    thinking = sampling.get("thinking_config")
    if not isinstance(thinking, dict) or thinking.get("thinking_budget") != 4096 or thinking.get("include_thoughts") is not True:
        raise ValueError("Canonical baseline requires thinking_budget=4096 and include_thoughts=true")
    notes.append("Sampling: exact original 0.20 baseline settings")

    expected_evaluation = {
        "timeout_seconds": 240,
        "max_tool_calls": 28,
        "max_time_minutes": 8,
        "max_turns": 80,
    }
    for key, expected in expected_evaluation.items():
        if evaluation.get(key) != expected:
            raise ValueError(f"Evaluation {key} must be {expected!r}; got {evaluation.get(key)!r}")
    notes.append("Evaluation budget: exact original 0.20 baseline settings")

    prompt = (submission_dir / "prompts/system.md").read_text(encoding="utf-8")
    if len(prompt.encode("utf-8")) != 3240:
        raise ValueError(
            "Canonical baseline prompt byte count changed; expected 3240 bytes, "
            f"got {len(prompt.encode('utf-8'))}. Use an experiment branch for prompt changes."
        )
    notes.append("System prompt: 3,240-byte original baseline payload")

    unexpected = sorted(
        p.relative_to(submission_dir).as_posix()
        for p in submission_dir.rglob("*")
        if p.is_file() and p.relative_to(submission_dir).as_posix() not in REQUIRED_FILES
    )
    if unexpected:
        raise ValueError("Unexpected files in canonical baseline submission: " + ", ".join(unexpected))
    notes.append("Payload: exactly four canonical files")
    return notes


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--submission-dir", type=Path, default=SUBMISSION)
    args = parser.parse_args()
    try:
        notes = validate(args.submission_dir.resolve())
    except Exception as exc:
        print(f"STATIC VALIDATION: FAIL\n{type(exc).__name__}: {exc}")
        return 1
    print("STATIC VALIDATION: PASS")
    for note in notes:
        print(f"  PASS: {note}")
    print("Not tested: official Kaggle compiler, real Gemma inference, hosted score.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
