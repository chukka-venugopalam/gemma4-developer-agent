# 14-Nov-2026 task-corpus analysis artifacts

These outputs summarize a user-run Kaggle analysis of the official 129-row development task corpus and its repository snapshots. The scripts are included for reproducibility; the official `tasks.jsonl` and snapshot archives are intentionally not copied into this repository.

## Files

- `task_anatomy_summary.json` — repository counts, single/multi-file totals, robust patch-size notes, and caveats.
- `repository_task_summary.csv` — per-repository averages reported by the Kaggle run.
- `multifile_task_inventory.csv` — task IDs, repositories, source-file counts, patch size, and short problem summaries for all 38 multi-file tasks.
- `shared_file_map.csv` — 37 named repeatedly modified source paths recovered from the user-run console output. The console summary reported 38; one path remains unrecovered and is not guessed.
- `fastapi_dependency_symbol_frequency.csv` — AST symbol counts for hunks in `fastapi/dependencies/utils.py`.
- `fastapi_dependency_task_symbols.csv` — task-to-symbol overlaps for 27 tasks.
- `fastapi_dependency_caller_edges_top.csv` — top caller/callee edges from the eight-snapshot AST scan. The source scan reported 160 call-site occurrences; this CSV contains only the 12 top aggregate edges, not all raw call-site rows.

## Reproduce on Kaggle

```bash
python tools/analyze_task_corpus.py \
  --tasks /kaggle/input/competitions/gemma-4-developer-agent/tasks.jsonl \
  --snapshots-dir /kaggle/input/competitions/gemma-4-developer-agent/snapshots \
  --output-dir /kaggle/working/gemma4_task_analysis
```

The current script generates full CSVs from the actual mounted task corpus and snapshots. The checked-in aggregate outputs are retained as the user's observed run, not silently recomputed from incomplete local data.

## Additional interpretation

The 38 multi-file tasks split by repository as FastAPI 24, Rich 11, Requests 2 and HTTPX 1. FastAPI dependency task examples and the static call-path interpretation are documented in `docs/DEPENDENCY_PIPELINE_ANALYSIS.md`.

## Additional interpretation

The 38 multi-file tasks split by repository as FastAPI 24, Rich 11, Requests 2 and HTTPX 1. FastAPI dependency task examples and the static call-path interpretation are documented in `docs/DEPENDENCY_PIPELINE_ANALYSIS.md`.

## Evidence limits

- Counts come from reference `patch` and `test_patch` fields, not Gemma-generated patches.
- AST function matches use reference-patch hunk line ranges against the task's base snapshot.
- Caller counts are occurrences across scanned source files in eight selected snapshots, not task counts.
- The analysis does not establish Gemma failure frequency or prove that a prompt change will improve the leaderboard.
