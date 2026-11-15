# Project status and next steps

**Updated:** 2026-11-14

## Current state

- Best observed public score: **0.20**.
- Exact baseline payload SHA-256: `be1aa4472ac81dcf801d459743d2ec774a5e03153959129ba96913eec0895747`.
- The same extracted baseline payload has received 0.15, 0.17, and 0.20 in separate hosted submissions. This is direct evidence of run-to-run score variation for identical payload content; it is not proof of the underlying cause.
- Latest visible screenshot (14 Nov): newest submission row 0.13; the preceding row is also 0.13, followed by 0.17, 0.12, 0.15, 0.12 and 0.18. The two newest rows are chronology-associated with NT02 then NT01, but the screenshot does not show submission IDs or ZIP hashes.
- The 0.15 experiment archive is byte-identical to B2 (`thinking_budget: 2048`). The 0.12 experiment archive is byte-identical to I02 (`max_output_tokens: 16384`).
- NT01 and NT02 are prompt-only navigation experiments. The two recent 0.13 rows are chronologically associated with NT02 (newest) and NT01 (second-newest), but those associations are not hash-proven. Do not claim either prompt change caused the score.
- `submission/` has been restored to the exact four-file 0.20 baseline payload. Prior graph/sub-agent candidate source is preserved in `research/experiments/2026-10-30-pre-nov14-canonical/`.

## Confirmed environment findings (Kaggle notebook, 2026-11-13)

- Python 3.13.15; PyTorch 2.11.0+cpu; CUDA unavailable in that notebook session.
- Competition input contained 129 task records and 129 `.tgz` repository snapshots.
- Official wheelhouse contained `swegemma 0.2.11`, `adk-submission 0.2.13`, `adk-eval-core 0.1.0`, and `google_adk 1.36.1` wheels.
- Those four packages were installed with `pip --no-index --no-deps`; `google-adk 2.7.1` was replaced with required 1.36.1.
- `swegemma.evaluate` import and `swegemma eval --help` succeeded after setting `LITELLM_LOCAL_MODEL_COST_MAP=True` in the process environment.
- The cause of the initial CLI/import hang was LiteLLM attempting a remote model-cost-map fetch in an offline notebook. The environment variable bypassed that fetch.
- Ports 8000, 8001 and 8080 were closed; no vLLM/Ollama/SGLang/Gemma server process was found.
- No Gemma 4 31B base checkpoint was present in `/kaggle/input` or the Hugging Face cache. Only two ~0.21 MB sample LoRA adapter files were found.
- `pip check` reported missing Google Cloud/telemetry dependencies and several pre-existing version conflicts. The CLI help worked after the LiteLLM workaround; do not blindly install the entire wheelhouse to resolve unrelated warnings.
- **Actual local Gemma inference was not run.** A previous smoke attempt without an endpoint failed to connect to `127.0.0.1:8000`. This is a runtime setup failure, not a model task score.

## Public task-corpus findings

- 129 tasks: FastAPI 67, Rich 48, Requests 13, HTTPX 1.
- Reference source patches: 91 single-file tasks and 38 multi-file tasks.
- All 129 task records included a test patch field. That does not authorize the agent to edit tests.
- `rich_3930` is a major patch-size outlier: 26 source files, 12,170 added lines, and 544 deleted lines. Rich's median added lines were 5; its mean dropped from 269.04 to 15.83 after excluding that outlier.
- 138 unique source files were reported; 38 were reported as touched by multiple tasks. The saved text output yields 37 clearly enumerated distinct paths, so one row of the original console list was not recovered into the CSV.
- `fastapi/dependencies/utils.py` was patched by 27 tasks. Its most frequent overlapping AST symbols were `get_dependant` (8), `analyze_param` (6), `request_params_to_args` (5), and `_extract_form_body` (5). Eleven hunks intersected module-level/unresolved code.
- An AST caller scan across eight selected snapshots yielded 160 call-site rows. The strongest observed path links routing -> dependency construction -> dependency solving -> parameter parsing/validation.

These are reference-patch and repository-structure observations. They do not reveal which tasks Gemma failed or why.

## Latest code-analysis findings (14-Nov-2026)

- Multi-file tasks by repository: FastAPI 24, Rich 11, Requests 2, HTTPX 1 (38 total).
- `fastapi/dependencies/utils.py` was touched by 27 task reference patches. The most frequent mapped definitions were `get_dependant` (8), `analyze_param` (6), `request_params_to_args` (5), and `_extract_form_body` (5).
- Static caller analysis across eight snapshots emitted 160 call-site occurrences. Most frequent edge: `solve_dependencies -> request_params_to_args` (32).
- Manually inspected examples include dependency scopes/caching (14262, 14419), OAuth2/OpenAPI scope propagation (14459), PEP 695 aliases (13920), query/header/cookie extra values (14356), validation aliases (14371), Pydantic deprecation warnings (14583, 14605), and invalid parameter annotation errors (14479).
- These are reference patches and snapshot AST results, not Gemma failure telemetry. See `docs/DEPENDENCY_PIPELINE_ANALYSIS.md`.

## Decisions

1. Preserve the exact 0.20 baseline. It is the highest observed configuration and the control for future experiments.
2. Do not treat 0.12 (output 16,384) or 0.15 (thinking 2,048) as improvements; both were below the baseline's best observed score.
3. Do not add mandatory caller tracing broadly. NT01's expanded navigation instructions were followed by a 0.13 screenshot; NT02 made tracing conditional and was also followed by a 0.13 screenshot. Exact archive-to-row mapping remains unverified, so this is a warning signal, not a causal result.
4. Do not add LoRA, sub-agents, or hard-coded FastAPI paths to the canonical baseline without a measured failure and paired evidence.
5. Obtain genuine model execution traces before claiming a task-family fix. The current Kaggle session did not contain the model checkpoint or endpoint.

## Priority order

### P0 — Preserve and accurately map score evidence

Keep every candidate ZIP, SHA-256, screenshot date/age, score, and confidence of score-to-hash attribution. Do not overwrite the baseline archive.

### P1 — Restore a repeatable runtime gate

Use `notebooks/mission12-current-runtime-preflight/Gemma4_Runtime_Evidence_Gate.ipynb`. Confirm a GPU, model checkpoint or endpoint, task data, snapshots, wheelhouse, and CLI readiness. A working CLI `--help` alone is not an inference test.

### P2 — Capture one genuine Gemma task trace

Only attempt an official-harness smoke test when a real model endpoint/checkpoint is available. Preserve task ID, model identity, start/end time, tool calls, patch, tool errors, exit code, and verification result. Separate environment failure from agent failure.

### P3 — Classify the first real failure

Use categories such as wrong target, missed caller/callee, wrong root cause, incomplete patch, malformed tool call, time exhaustion, empty patch, and verification failure. Prioritize by observed frequency, not reference-patch frequency.

### P4 — Make one evidence-backed candidate change

Use the original baseline as source. Change one intervention; record source diff, ZIP hash, static test results, official preflight result, and hosted score. Do not infer improvement from a single noisy score.

## Explicit blockers

- No local Gemma base weights or model server in the 2026-11-13 notebook session.
- No Gemma-generated task traces or patch outcomes for the 129 development tasks.
- Recent 0.13 screenshot rows are not linked to exact Kaggle submission IDs or ZIP hashes.
- Public task reference patches are not evidence of the model's failure distribution.
