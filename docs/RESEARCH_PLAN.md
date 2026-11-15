# Research Plan — evidence-led agent improvement

## Current goal

Improve on the best observed 0.20 public score while preserving that exact payload as the control. One additional solved task is the near-term public-score step under the previously inferred 58-task public split; the exact denominator should be confirmed from the competition's current scoring materials before using it as a hard metric.

## Evidence already collected

1. **Score variance:** the same extracted 0.20 baseline payload was observed at 0.15, 0.17 and 0.20 on separate hosted submissions.
2. **Task anatomy:** 129 tasks; 91 single-file and 38 multi-file source patches. One Rich task (`rich_3930`) contributes a 12,170-line Unicode-data patch and dominates Rich's mean patch size.
3. **Shared source files:** 138 unique files were reported, 38 touched by multiple tasks. `fastapi/dependencies/utils.py` was touched by 27 tasks; `fastapi/routing.py` by 16; `fastapi/_compat/v2.py` by 13; `fastapi/openapi/utils.py` by 12.
4. **Dependency symbols:** the four most frequent AST symbols intersecting `fastapi/dependencies/utils.py` hunks were `get_dependant` (8 tasks), `analyze_param` (6), `request_params_to_args` (5), and `_extract_form_body` (5).
5. **Caller structure:** a static scan of eight selected snapshots produced 160 call-site rows; frequent edges included `solve_dependencies -> request_params_to_args` and parameter parsing -> model-field validation.
6. **Multi-file family mix:** FastAPI 24, Rich 11, Requests 2, HTTPX 1.
7. **Dependency examples:** scopes/caching (14262, 14419), OAuth2/OpenAPI (14459), PEP 695 aliases (13920), repeated query/header/cookie values (14356), validation aliases (14371), Pydantic deprecation warnings (14583/14605), parameter error messaging (14479).
8. **Caller analysis:** 160 static call-site occurrences across eight selected snapshots; top edge `solve_dependencies -> request_params_to_args` (32).
9. **Limitations:** all of the above are reference-patch / snapshot observations, not Gemma-generated failure traces.

## Experiments that did not demonstrate improvement

- Thinking 4096→2048: hash-matched score 0.15.
- Output 8192→16384: hash-matched score 0.12.
- Expanded and selective navigation prompts: followed by 0.13 screenshot rows, but exact submission-ID/hash mapping is unavailable.
- Temperature and timeout variants have no exact score mapping in the evidence currently stored.

## Next stages

### Stage A — Runtime enablement

Use the Mission 12 preflight notebook. A local experiment is only valid if a model checkpoint or working model endpoint exists. The 2026-11-13 session had no base checkpoint, no model server, CPU-only PyTorch, and therefore could not run Gemma.

### Stage B — Capture real task traces

For a small sample of actual model tasks, record prompt, tool calls, tool outputs/errors, timestamps, final diff, and verifier result. Classify failures into localization, wrong root cause, incomplete implementation, tool schema errors, patch submission, test/verification, timeout, or environment.

### Stage C — Prioritize a single failure mechanism

Use observed Gemma traces to select an intervention. Reference-patch hotspots can guide where to instrument but cannot substitute for Gemma failures. NT01 and NT02 were followed by 0.13 screenshot rows, but score-to-archive mapping is chronology-only; do not assert causality.

### Stage D — Paired experiment

Run baseline and one candidate on the same fixed tasks under the same model runtime, budget and harness. Store per-task outcomes and patch hashes. Repeat where possible; report uncertainty and avoid selecting a favorable factor from many uncorrected comparisons.

### Stage E — Hosted score

Only then use a Kaggle submission opportunity. Record exact ZIP SHA-256, submission status, score, and screenshot evidence.

## Do not do

- Do not add repository-specific FastAPI instructions to the global prompt.
- Do not add mandatory graph/caller exploration without an observed navigation failure.
- Do not add adapters with unverified/nonzero learned updates or sub-agents without paired evidence.
- Do not infer Gemma failure frequency from reference patch size or path counts.
- Do not label static validation as a Gemma evaluation.
