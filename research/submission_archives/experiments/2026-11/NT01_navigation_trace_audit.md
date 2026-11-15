# Gemma 4 Navigation-Trace Candidate Audit

## Source baseline
- Extracted from `all submissions.zip` member `score-0.20.zip`.
- Original baseline archive SHA-256: `be1aa4472ac81dcf801d459743d2ec774a5e03153959129ba96913eec0895747`.
- Candidate archive SHA-256: `66047491c144a406577e1c3c76a98928d01505a68edf675b36de82508d2c319f`.

## Evidence motivating the experiment
The user's 129-task analysis found repeated edits to shared FastAPI dependency-path symbols. In `fastapi/dependencies/utils.py`, the reference patches touch `get_dependant` (8 tasks), `analyze_param` (6), `request_params_to_args` (5), and `_extract_form_body` (5). The caller map shows a coherent execution path: routing `__init__` calls `get_dependant`; `solve_dependencies` calls `request_params_to_args`; request-parameter and request-body processing call `_validate_value_with_model_field`; body parsing also calls `_extract_form_body`.

These are reference-patch and source-snapshot observations. They do **not** prove that Gemma failed on these tasks or that navigation caused the historical score gap.

## Single treatment
Only `prompts/system.md` changed. The new conditional instruction asks the agent to trace one direct caller and/or one downstream helper/consumer for shared or cross-file behavior, with a maximum of two additional source ranges and an explicit limit to keep editing by tool call 12.

## Controls held identical
- `agent.yaml`
- `eval_config.yaml` (240-second command timeout, 28 calls, 8 minutes, 80 turns)
- `configs/sampling.yaml` (temperature 1.0, top_p 0.95, top_k 64, output 8192, thinking 4096, include_thoughts true)
- Model and six tools

## Validation
- ZIP integrity: passed.
- Exactly four members: passed.
- Exactly one changed member (`prompts/system.md`): passed.
- Agent configuration, evaluation budget, and sampling bytes identical to original: passed.
- Benchmark status: **not run**. Current Kaggle runtime has no Gemma 31B checkpoint or local model server. The change is an unbenchmarked experiment.

## Decision rule
Submit only as an isolated experiment. Compare its public score with the original 0.20 baseline, recognizing observed run-to-run variation. Do not claim improvement from one result alone. Preserve the baseline archive unchanged.
