#!/usr/bin/env python3
"""Analyze the public SWE task corpus and reference patches without running Gemma.

Example (inside Kaggle):
  python tools/analyze_task_corpus.py \
    --tasks /kaggle/input/competitions/gemma-4-developer-agent/tasks.jsonl \
    --snapshots-dir /kaggle/input/competitions/gemma-4-developer-agent/snapshots \
    --output-dir /kaggle/working/gemma4_task_analysis

This script analyzes task specifications and reference patches only. It does not
measure the agent's own success or failure rate.
"""
from __future__ import annotations

import argparse
import ast
import csv
import json
import re
import tarfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable

TARGET_FILE = "fastapi/dependencies/utils.py"
TARGET_SYMBOLS = {
    "get_dependant", "analyze_param", "request_params_to_args",
    "_extract_form_body", "solve_dependencies",
    "_validate_value_with_model_field", "get_parameterless_sub_dependant",
}
DEFAULT_CALLER_TASKS = [
    "fastapi_14262", "fastapi_14419", "fastapi_14459", "fastapi_13920",
    "fastapi_14356", "fastapi_14371", "fastapi_14372", "fastapi_14479",
]


def load_tasks(path: Path) -> list[dict[str, Any]]:
    tasks: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON at {path}:{line_no}: {exc}") from exc
            if not isinstance(row, dict) or not row.get("instance_id"):
                raise ValueError(f"Task row {line_no} lacks instance_id")
            tasks.append(row)
    return tasks


def patch_file_paths(patch: str) -> list[str]:
    """Return unique b-side paths from git diff headers, including deleted paths."""
    paths: list[str] = []
    for line in (patch or "").splitlines():
        if line.startswith("diff --git "):
            match = re.match(r"^diff --git a/(.+) b/(.+)$", line)
            if match:
                paths.append(match.group(2))
    if not paths:
        # Fallback for unified patches lacking diff --git headers.
        for line in (patch or "").splitlines():
            if line.startswith("+++ b/"):
                paths.append(line[6:])
    return sorted(set(paths))


def patch_stats(patch: str) -> dict[str, Any]:
    lines = (patch or "").splitlines()
    paths = patch_file_paths(patch)
    added = sum(1 for line in lines if line.startswith("+") and not line.startswith("+++"))
    deleted = sum(1 for line in lines if line.startswith("-") and not line.startswith("---"))
    new_files = sum(1 for line in lines if line == "--- /dev/null")
    removed_files = sum(1 for line in lines if line == "+++ /dev/null")
    return {
        "paths": paths,
        "file_count": len(paths),
        "added": added,
        "deleted": deleted,
        "new_files": new_files,
        "removed_files": removed_files,
    }


def extract_hunks_for_file(patch: str, target: str) -> list[tuple[int, int]]:
    current = None
    hunks: list[tuple[int, int]] = []
    pattern = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
    for line in (patch or "").splitlines():
        if line.startswith("+++ b/"):
            current = line[6:]
        elif line.startswith("+++ /dev/null"):
            current = None
        if current != target:
            continue
        match = pattern.match(line)
        if match:
            hunks.append((int(match.group(1)), int(match.group(2) or 1)))
    return hunks


def snapshot_source(snapshot_dir: Path, instance_id: str, target: str) -> str | None:
    archive = snapshot_dir / f"{instance_id}.tgz"
    if not archive.is_file():
        return None
    try:
        with tarfile.open(archive, "r:gz") as tar:
            matches = [m for m in tar.getmembers() if m.isfile() and m.name.endswith(target)]
            if not matches:
                return None
            # Prefer the shortest matching archive path to avoid nested duplicate fixtures.
            member = min(matches, key=lambda item: len(item.name))
            stream = tar.extractfile(member)
            if stream is None:
                return None
            return stream.read().decode("utf-8", errors="replace")
    except (tarfile.TarError, OSError):
        return None


def symbols_overlapping_hunks(source: str, hunks: list[tuple[int, int]]) -> list[str]:
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return ["AST_PARSE_ERROR"]
    nodes = [
        node for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
    ]
    found: set[str] = set()
    for start, count in hunks:
        first = max(1, start - 1) if count == 0 else start
        last = start + 1 if count == 0 else start + count - 1
        overlap = [
            node for node in nodes
            if node.lineno <= last and getattr(node, "end_lineno", node.lineno) >= first
        ]
        if not overlap:
            found.add("MODULE_LEVEL_OR_UNRESOLVED")
            continue
        overlap.sort(key=lambda node: getattr(node, "end_lineno", node.lineno) - node.lineno)
        node = overlap[0]
        found.add(f"{type(node).__name__}:{node.name}")
    return sorted(found)


class CallVisitor(ast.NodeVisitor):
    def __init__(self, task_id: str, path: str, symbols: set[str]):
        self.task_id = task_id
        self.path = path
        self.symbols = symbols
        self.stack: list[str] = []
        self.rows: list[dict[str, Any]] = []

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self.stack.append(node.name)
        self.generic_visit(node)
        self.stack.pop()

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        self.stack.append(node.name)
        self.generic_visit(node)
        self.stack.pop()

    def visit_Call(self, node: ast.Call) -> None:
        func = node.func
        target = func.id if isinstance(func, ast.Name) else func.attr if isinstance(func, ast.Attribute) else None
        if target in self.symbols:
            self.rows.append({
                "task": self.task_id,
                "file": self.path,
                "caller": self.stack[-1] if self.stack else "<module>",
                "target": target,
                "line": node.lineno,
            })
        self.generic_visit(node)


def analyze_callers(snapshot_dir: Path, tasks: list[dict[str, Any]], task_ids: Iterable[str]) -> list[dict[str, Any]]:
    wanted = set(task_ids)
    output: list[dict[str, Any]] = []
    for task in tasks:
        instance_id = task.get("instance_id")
        if instance_id not in wanted:
            continue
        archive = snapshot_dir / f"{instance_id}.tgz"
        if not archive.is_file():
            continue
        try:
            with tarfile.open(archive, "r:gz") as tar:
                for member in tar.getmembers():
                    if not member.isfile() or not member.name.endswith(".py") or member.size > 2_000_000:
                        continue
                    stream = tar.extractfile(member)
                    if stream is None:
                        continue
                    try:
                        source = stream.read().decode("utf-8", errors="replace")
                        tree = ast.parse(source)
                    except (SyntaxError, UnicodeDecodeError):
                        continue
                    visitor = CallVisitor(instance_id, member.name, TARGET_SYMBOLS)
                    visitor.visit(tree)
                    output.extend(visitor.rows)
        except (tarfile.TarError, OSError):
            continue
    return output


def write_csv(path: Path, rows: list[dict[str, Any]], fields: list[str] | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if fields is None:
        fields = list(rows[0]) if rows else []
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def analyze(tasks_path: Path, snapshots_dir: Path, output_dir: Path, caller_task_ids: list[str] | None = None) -> dict[str, Any]:
    tasks = load_tasks(tasks_path)
    rows: list[dict[str, Any]] = []
    repo_counts: Counter[str] = Counter()
    shared: dict[tuple[str, str], set[str]] = defaultdict(set)
    dep_task_rows: list[dict[str, Any]] = []
    dep_symbol_counts: Counter[str] = Counter()
    unresolved_snapshots: list[str] = []

    for task in tasks:
        instance_id = task["instance_id"]
        repo = task.get("repo", "UNKNOWN")
        repo_counts[repo] += 1
        source = patch_stats(task.get("patch", ""))
        tests = patch_stats(task.get("test_patch", ""))
        for path in source["paths"]:
            shared[(repo, path)].add(instance_id)

        statement = task.get("problem_statement") or ""
        hints = task.get("hints_text") or ""
        rows.append({
            "instance_id": instance_id,
            "repo": repo,
            "base_commit": task.get("base_commit", ""),
            "problem_length": len(statement),
            "hints_length": len(hints),
            "source_files": source["file_count"],
            "source_added": source["added"],
            "source_deleted": source["deleted"],
            "new_files": source["new_files"],
            "removed_files": source["removed_files"],
            "test_patch_present": bool(task.get("test_patch")),
            "test_files": tests["file_count"],
            "test_added": tests["added"],
            "test_deleted": tests["deleted"],
            "source_paths": ";".join(source["paths"]),
            "test_paths": ";".join(tests["paths"]),
        })

        hunks = extract_hunks_for_file(task.get("patch", ""), TARGET_FILE)
        if hunks:
            source_text = snapshot_source(snapshots_dir, instance_id, TARGET_FILE)
            if source_text is None:
                unresolved_snapshots.append(instance_id)
            else:
                symbols = symbols_overlapping_hunks(source_text, hunks)
                dep_symbol_counts.update(symbols)
                dep_task_rows.append({"instance_id": instance_id, "symbols": ";".join(symbols)})

    shared_rows = [
        {"repo": repo, "source_file": path, "task_count": len(ids), "task_ids": ";".join(sorted(ids))}
        for (repo, path), ids in sorted(shared.items(), key=lambda item: (-len(item[1]), item[0][0], item[0][1]))
        if len(ids) >= 2
    ]
    repo_rows: list[dict[str, Any]] = []
    for repo, count in sorted(repo_counts.items()):
        group = [row for row in rows if row["repo"] == repo]
        def mean(key: str) -> float:
            return round(sum(float(item[key]) for item in group) / len(group), 4) if group else 0.0
        repo_rows.append({
            "repo": repo, "tasks": count,
            "avg_source_files": mean("source_files"),
            "avg_source_added": mean("source_added"),
            "avg_source_deleted": mean("source_deleted"),
            "avg_test_files": mean("test_files"),
        })
    symbol_rows = [{"symbol": symbol, "task_count": count} for symbol, count in dep_symbol_counts.most_common()]
    caller_rows = analyze_callers(snapshots_dir, tasks, caller_task_ids or DEFAULT_CALLER_TASKS)
    caller_counts: Counter[tuple[str, str, str]] = Counter(
        (row["caller"], row["target"], row["file"]) for row in caller_rows
    )
    caller_summary = [
        {"caller": caller, "callee": target, "file": path, "observed_occurrences": count}
        for (caller, target, path), count in caller_counts.most_common()
    ]

    output_dir.mkdir(parents=True, exist_ok=True)
    write_csv(output_dir / "task_anatomy.csv", rows)
    write_csv(output_dir / "repository_summary.csv", repo_rows)
    write_csv(output_dir / "shared_file_map.csv", shared_rows)
    write_csv(output_dir / "fastapi_dependency_task_symbols.csv", dep_task_rows, ["instance_id", "symbols"])
    write_csv(output_dir / "fastapi_dependency_symbol_frequency.csv", symbol_rows, ["symbol", "task_count"])
    write_csv(output_dir / "fastapi_dependency_call_sites.csv", caller_rows, ["task", "file", "caller", "target", "line"])
    write_csv(output_dir / "fastapi_dependency_caller_summary.csv", caller_summary, ["caller", "callee", "file", "observed_occurrences"])

    summary = {
        "task_count": len(tasks),
        "repository_counts": dict(repo_counts),
        "single_file_tasks": sum(row["source_files"] == 1 for row in rows),
        "multi_file_tasks": sum(row["source_files"] > 1 for row in rows),
        "tasks_with_test_patch": sum(bool(row["test_patch_present"]) for row in rows),
        "unique_modified_files": len(shared),
        "files_modified_by_multiple_tasks": len(shared_rows),
        "dependency_utils_tasks": len(dep_task_rows),
        "dependency_snapshot_unresolved": unresolved_snapshots,
        "caller_task_ids": caller_task_ids or DEFAULT_CALLER_TASKS,
        "caller_relationship_rows": len(caller_rows),
        "note": "Reference-patch anatomy and AST relationships only; not Gemma failure telemetry or benchmark results.",
    }
    (output_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tasks", type=Path, required=True)
    parser.add_argument("--snapshots-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--caller-task-ids", nargs="*", default=DEFAULT_CALLER_TASKS)
    args = parser.parse_args()
    summary = analyze(args.tasks, args.snapshots_dir, args.output_dir, args.caller_task_ids)
    print(json.dumps(summary, indent=2))
    print(f"\nAnalysis outputs: {args.output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
