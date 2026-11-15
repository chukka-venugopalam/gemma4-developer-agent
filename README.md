# Gemma 4 Developer Agent — Research and Submission Repository

This repository tracks the user's Gemma 4 Developer Agent competition work: the score-backed baseline, candidate archives, task-corpus analysis, runtime preflight, and experiment evidence.

## Current state (14 November 2026)

- **Best observed public score:** 0.20.
- **Score-backed baseline:** exact four-file payload archived at `research/submission_archives/historical/baseline-0.20-original-payload.zip` (SHA-256 `be1aa4472ac81dcf801d459743d2ec774a5e03153959129ba96913eec0895747`).
- **Canonical `submission/`:** restored from that exact baseline payload. It is the control to preserve, not a claim that its expected score is always 0.20.
- **Repeated baseline outcomes:** the same extracted payload has been observed at 0.15, 0.17, and 0.20 across separate hosted submissions. Treat single-run score differences cautiously.
- **Latest visible score sequence (14 Nov screenshot):** newest rows are 0.13 and 0.13, followed by 0.17, 0.12, 0.15, 0.12 and 0.18. The newest two rows are chronology-associated with NT02 and NT01, respectively; no submission IDs or ZIP hashes are shown.
- **Recent hash-matched trials:** B2 (thinking budget 2,048) scored 0.15; I02 (output limit 16,384) scored 0.12. These are below the best baseline observation and are not promoted.
- **Other experiments:** I01, T01 and T02 have no exact score-to-hash mapping. NT01 and NT02 were followed by 0.13 screenshot rows, but attribution is chronology-only.
- **Local inference:** the official evaluator CLI can be installed and initialized in the current Kaggle notebook after an offline LiteLLM setting is applied. Actual local Gemma execution remains blocked in that session: CPU-only PyTorch, no 31B checkpoint, and no local model endpoint.
- **Public task analysis:** 129 task records and 129 `.tgz` snapshots are present. The reference-patch analysis found 91 single-file tasks and 38 multi-file tasks. These describe task requirements, not Gemma failure frequencies.

The immediate research priority is task-level execution evidence. Do not treat reference patches as if they were Gemma-generated patches.

## Repository layout

- `submission/` — canonical score-backed four-file baseline source used by the deterministic builder.
- `research/submission_archives/` — exact ZIP artifacts, SHA-256 manifest, and candidate history.
- `research/analysis/2026-11-14/` — task anatomy, multi-file inventory, shared-file map, FastAPI dependency symbols and caller edges.
- `docs/DEPENDENCY_PIPELINE_ANALYSIS.md` — interprets the FastAPI dependency hotspot while documenting limits of reference-patch evidence.
- `research/experiments/` — preserved prior candidate source and experiment packages.
- `notebooks/mission12-current-runtime-preflight/` — corrected Kaggle runtime/evidence-gate notebook.
- `evaluation/results/` — screenshot observations and experiment ledger.
- `tools/` — deterministic ZIP builder, static validator, repository checker, and task-corpus analysis script.
- `docs/` — competition requirements, evidence, decisions, runtime status, and next steps.

## Build and validate the canonical baseline

Requires Python 3.10+. Install development dependencies with `python -m pip install -r requirements-dev.txt`.

```bash
python tools/validate_submission.py
python tools/build_submission.py --output dist/submission.zip
python tools/check_repo.py
python -m pytest -q
# or: python -m unittest discover -s tests -v
```

The builder writes `agent.yaml` at the ZIP root and uses stable ZIP timestamps for reproducible output. The generated ZIP has the same four extracted payload files as the archived 0.20 baseline, but deterministic ZIP metadata can make the container SHA-256 differ from the originally uploaded archive. Static validation is **not** the official Kaggle compiler, Gemma inference, or a score prediction.

## Re-run public task analysis in Kaggle

Attach the official competition dataset, then run:

```bash
python tools/analyze_task_corpus.py \
  --tasks /kaggle/input/competitions/gemma-4-developer-agent/tasks.jsonl \
  --snapshots-dir /kaggle/input/competitions/gemma-4-developer-agent/snapshots \
  --output-dir /kaggle/working/gemma4_task_analysis
```

The script creates task anatomy, repository summaries, repeated-file maps, FastAPI dependency symbol maps, and caller summaries. It does not launch Gemma or classify Gemma failures.

## Evidence discipline

Every candidate should be recorded with its ZIP SHA-256. Distinguish:

1. **Observed:** a Kaggle screenshot or output directly shows a score/status.
2. **Hash-matched:** the scored archive bytes are available and match a candidate hash.
3. **Chronology-inferred:** the score likely corresponds to a candidate based on submission order, but Kaggle did not expose the submission ID/hash.
4. **Unknown:** no reliable mapping is available.

Never claim a candidate improves the score from static validation alone. See `docs/SCORE_OBSERVATIONS.md`, `docs/EXPERIMENT_LOG.md`, and `docs/STATUS_AND_NEXT_STEPS.md`.
