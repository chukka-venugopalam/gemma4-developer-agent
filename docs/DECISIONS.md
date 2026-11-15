# Engineering Decisions

## DEC-000 — Submission source of truth

Status: ACTIVE

`submission/` is the canonical source used to construct the final competition archive. Research artifacts must not silently overwrite production submission files.

## DEC-001 — Restore the exact observed 0.20 baseline

Status: ACTIVE (14-Nov-2026)

The canonical `submission/` directory is restored from the exact four-file payload in `research/submission_archives/historical/baseline-0.20-original-payload.zip`. Its archive SHA-256 is `be1aa4472ac81dcf801d459743d2ec774a5e03153959129ba96913eec0895747`. The payload has repeated hosted observations at 0.15, 0.17 and 0.20. Preserve it as the control; do not describe 0.20 as its deterministic expected score.

## DEC-002 — No mandatory navigation trace in the baseline

Status: ACTIVE

The 129-task reference analysis shows recurring FastAPI dependency files and call relationships, but it does not show Gemma's own failures. NT01 and NT02 were followed by 0.13 screenshot observations; exact score-to-hash mapping is not available. Keep navigation research outside the canonical baseline until Gemma-generated traces demonstrate a specific navigation failure.

## DEC-003 — Local model execution is blocked until a checkpoint or endpoint exists

Status: ACTIVE

The 2026-11-13 Kaggle runtime had official CLI packages and successful CLI startup after `LITELLM_LOCAL_MODEL_COST_MAP=True`, but CPU-only PyTorch, no Gemma 4 31B checkpoint, and no local server. Do not call reference-patch analysis or CLI `--help` a model evaluation.

## DEC-004 — Preserve all candidate ZIPs and exact hashes

Status: ACTIVE

Candidate archives are immutable evidence. Register new candidates in `research/submission_archives/manifest.csv`; never overwrite a previous artifact. Scores without hash mapping must say so explicitly.
