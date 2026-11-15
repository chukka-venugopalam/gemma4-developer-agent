# Latest repository update — 14 November 2026

## Executive state

- Best observed hosted score remains **0.20** for the exact original four-file baseline payload.
- The same extracted baseline payload was separately observed at 0.15, 0.17 and 0.20. This demonstrates run-to-run score variation for identical payload content; it does not identify the cause.
- The latest supplied 14-November submissions screenshot shows the newest two rows at **0.13**, followed by 0.17, 0.12, 0.15 and 0.12. The newest two rows are chronologically associated with NT02 and NT01 respectively, but the screenshot exposes neither a submission ID nor an archive hash. Treat those associations as chronology-only, not hash-proven.
- The canonical `submission/` directory remains byte-for-byte the four-file 0.20 baseline control. No experimental prompt is promoted to canonical.

## Recent scored and unscored experiments

| Candidate | Change | Score evidence | Evidence strength | Decision |
|---|---|---:|---|---|
| Baseline | None; exact original payload | 0.15, 0.17, 0.20 on separate runs | Same extracted payload; hosted observations | Preserve as control |
| B2 | Thinking budget 4096 → 2048 | 0.15 | ZIP hash matched to uploaded scored archive | Do not adopt |
| I02 | Output cap 8192 → 16384 | 0.12 | ZIP hash matched to uploaded scored archive | Do not adopt |
| NT01 | Expanded/mandatory caller tracing | 0.13 row followed submission | Chronology-only | No demonstrated improvement; do not adopt |
| NT02 | Conditional/selective caller tracing | Newest 0.13 row followed submission | Chronology-only | No demonstrated improvement; do not adopt |
| B1, I01, T01, T02 | Other isolated or mixed experiments | No exact score-to-hash evidence | Unknown | Keep archived; no promotion |

Do not say NT01 or NT02 caused a 0.13 score. The Kaggle screenshot uses generic `submission.zip` labels and does not expose submission IDs or hashes.

## Public task-corpus analysis

The official development corpus observed in Kaggle contained 129 task records and 129 `.tgz` repository snapshots:

| Repository | Tasks | Average source files per reference patch | Average added lines | Average deleted lines |
|---|---:|---:|---:|---:|
| FastAPI | 67 | 2.46 | 72.39 | 42.46 |
| Rich | 48 | 1.90 | 269.04 | 18.15 |
| Requests | 13 | 1.15 | 4.62 | 2.23 |
| HTTPX | 1 | 7.00 | 57.00 | 22.00 |

There were 91 single-file and 38 multi-file reference source patches. Every task row included a `test_patch` field; this is an evaluation artifact, not permission for the agent to edit tests.

`rich_3930` is a substantial outlier: 26 source files, 12,170 added lines and 544 deleted lines, largely associated with Unicode grapheme data. Rich's median added-line count was 5; its mean was 269.04 and fell to 15.83 when `rich_3930` was excluded. Do not build a global strategy from that mean.

## Shared-file map

The Kaggle output reported 138 unique modified source files and 38 files touched by multiple tasks. The saved console transcript supports 37 distinct path rows; one row could not be recovered and is not invented. The checked-in CSV now includes 37 recoverable rows.

Highest-frequency files:

| File | Tasks |
|---|---:|
| `fastapi/dependencies/utils.py` | 27 |
| `fastapi/routing.py` | 16 |
| `fastapi/_compat/v2.py` | 13 |
| `fastapi/openapi/utils.py` | 12 |
| `fastapi/applications.py` | 7 |
| `rich/console.py` | 7 |
| `fastapi/dependencies/models.py` | 7 |
| `rich/cells.py` | 6 |

These are reference-patch frequencies, not Gemma's error frequencies.

## FastAPI dependency hot spot

`fastapi/dependencies/utils.py` was touched by 27 tasks. AST mapping of the old-side hunk locations to definitions produced these most frequent overlaps:

| Symbol | Tasks |
|---|---:|
| `get_dependant` | 8 |
| `analyze_param` | 6 |
| `request_params_to_args` | 5 |
| `_extract_form_body` | 5 |
| `_validate_value_with_model_field` | 3 |
| `get_typed_return_annotation` | 3 |
| `get_parameterless_sub_dependant` | 3 |
| module-level or unresolved hunk | 11 |

Examples manually inspected from the reference patches:

- Dependency scopes and caching: `fastapi_14262`, `fastapi_14419`.
- OAuth2 scopes/OpenAPI flattening: `fastapi_14459`.
- PEP 695 type aliases: `fastapi_13920`.
- Query/header/cookie extra repeated values: `fastapi_14356`.
- Request parameter/body validation aliases: `fastapi_14371`.
- Pydantic v1 deprecation behavior: `fastapi_14583`, `fastapi_14605`.
- Invalid query parameter annotation errors: `fastapi_14479`.

A static AST caller scan over eight selected snapshots produced 160 call-site rows. The most frequent observed edges were:

| Caller | Callee | Occurrences |
|---|---|---:|
| `solve_dependencies` | `request_params_to_args` | 32 |
| `request_params_to_args` | `_validate_value_with_model_field` | 16 |
| `request_body_to_args` | `_validate_value_with_model_field` | 16 |
| routing `app` | `solve_dependencies` | 16 |
| routing `__init__` | `get_dependant` | 16 |
| routing `__init__` | `get_parameterless_sub_dependant` | 16 |
| `get_parameterless_sub_dependant` | `get_dependant` | 8 |
| `get_dependant` | `analyze_param` | 8 |
| `get_dependant` | `get_dependant` | 8 |
| `solve_dependencies` | `get_dependant` | 8 |
| `solve_dependencies` | `solve_dependencies` | 8 |
| `request_body_to_args` | `_extract_form_body` | 8 |

The 160 count is call-site occurrences across selected source snapshots, not unique tasks. It is static source analysis, not traces from a running Gemma agent.

## Runtime preflight

The 13-November Kaggle notebook session established:

- Python 3.13.15; PyTorch 2.11.0+cpu; CUDA unavailable in that session.
- 129 task records and 129 snapshot `.tgz` archives present.
- Official wheels installed: `swegemma==0.2.11`, `adk-submission==0.2.13`, `adk-eval-core==0.1.0`, `google-adk==1.36.1`.
- `swegemma.evaluate` import and `swegemma eval --help` succeeded after setting `LITELLM_LOCAL_MODEL_COST_MAP=True` in the process environment. The earlier hang was LiteLLM attempting a remote model-cost-map fetch in an offline notebook.
- Ports 8000, 8001 and 8080 were closed; no local inference server was detected.
- No Gemma 4 31B checkpoint was found in `/kaggle/input` or Hugging Face cache; only two approximately 0.21 MB sample LoRA adapters were present.

Therefore **no actual local Gemma inference was run**. CLI help success is not an agent evaluation, and the `127.0.0.1:8000` connection refusal is a runtime setup failure, not a zero score.

## Current research decision

1. Preserve the original 0.20 payload as the canonical control.
2. Do not promote the NT01/NT02 caller-tracing prompts; no score improvement is demonstrated and their score mapping is chronology-only.
3. Do not promote B2 or I02; their hash-matched scores were below the baseline's best observed score.
4. Do not add hard-coded FastAPI knowledge, graph tools, sub-agents or adapters to the global agent without evidence from actual Gemma tool traces.
5. The next useful evidence is a genuine baseline task trace with task ID, model identity, timestamps, tool calls, tool outputs/errors, final patch, submission result and verifier result. The currently documented Kaggle notebook environment lacks the base checkpoint and local endpoint needed to produce that trace.

## Repository changes in this update

- Restored the canonical `submission/` to the exact original baseline payload.
- Preserved earlier experimental source and all recent candidate ZIPs separately.
- Added a reusable task-corpus analyzer and outputs for task anatomy, shared-file frequency, AST hunk symbols and caller edges.
- Corrected three screenshot extensions from `.png` to `.jpg` to match their actual JPEG encoding.
- Fixed the static validator, deterministic ZIP builder and test imports; added task-analysis tests.
- Updated the runtime preflight notebook to count `.tgz` snapshots and set the LiteLLM offline environment variable for the CLI subprocess.

## Validation performed locally

- `python tools/validate_submission.py` — passed.
- `python tools/build_submission.py --output /tmp/gemma4_baseline_rebuild.zip` — passed.
- `python tools/check_repo.py` — passed; all 14 archived submission hashes verified and no configured high-confidence secret patterns found.
- `python -m pytest -q` — 15 passed, 1 subtest passed.
- `python -m py_compile tools/*.py tests/*.py` — passed.

These are repository and static-package checks, not official Kaggle compilation, real Gemma inference, or hosted score validation.
