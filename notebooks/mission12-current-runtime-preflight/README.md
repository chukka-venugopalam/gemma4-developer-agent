# Mission 12 — Current Runtime Preflight

This notebook is a **diagnostic gate**, not an agent score runner. It checks the competition task file, `.tgz` snapshots, official wheelhouse, the SWE-Gemma CLI, the original baseline directory, GPU visibility, local model weights, and OpenAI-compatible local endpoints.

## Run

1. Attach the Gemma 4 Developer Agent competition dataset.
2. Attach the official Gemma 4 wheelhouse dataset.
3. Attach the original baseline dataset.
4. Keep Internet disabled for the competition-compatible preflight.
5. Run all cells top-to-bottom.
6. Download `/kaggle/working/gemma4_diagnostic_report.json`.

The notebook explicitly counts snapshot `.tgz` archives; they are not expected to be directories. It sets `LITELLM_LOCAL_MODEL_COST_MAP=True` in the CLI subprocess environment to prevent LiteLLM from trying to fetch its remote model-cost map when the notebook is offline.

## Observed 2026-11-13 runtime result

- Python: 3.13.15.
- `swegemma==0.2.11`, `adk-submission==0.2.13`, `adk-eval-core==0.1.0`, `google-adk==1.36.1` installed from the official wheelhouse with `--no-deps`.
- `from swegemma.evaluate import EvalConfig, Evaluator` succeeded after setting `LITELLM_LOCAL_MODEL_COST_MAP=True`.
- `swegemma eval --help` exited 0 with that environment variable set.
- 129 task records and 129 `.tgz` repository snapshots were mounted.
- PyTorch was `2.11.0+cpu`; CUDA was unavailable in that notebook session.
- Ports 8000, 8001 and 8080 were closed; no local model server process was detected.
- No Gemma base checkpoint was present. Only the two small sample LoRA adapter files (about 0.21 MB each) were found.
- Therefore actual local Gemma inference remained BLOCKED. No 129-task agent evaluation was run in that session.

See `docs/2026-11-14-runtime-preflight.md` for the full observed findings and caveats.
