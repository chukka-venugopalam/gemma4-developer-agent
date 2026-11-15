# Harness and Kaggle runtime audit

## Known submission envelope

The canonical baseline payload uses:

- Model: `gemma-4-31b-it-qat-w4a16-ct`
- Six tools: `run_command`, `read_file`, `edit_file`, `write_file`, `get_status`, `submit_patch`
- Sampling: temperature 1.0, top-p 0.95, top-k 64, max output 8192
- Thinking: budget 4096, `include_thoughts: true`
- Evaluation: command timeout 240s, 28 tool calls, 8 minutes, 80 turns

This records the observed score-backed baseline payload, not a claim that every configuration in the repository has been compiler-tested.

## Offline Kaggle runtime findings (2026-11-13)

### Inputs

- `tasks.jsonl`: 129 records.
- `snapshots/`: 129 `.tgz` files. They are archive files, not directories; code that counts only subdirectories will incorrectly report zero snapshots.
- Official wheelhouse: 41 wheels.

### Official package versions

The wheelhouse included and the notebook installed:

- `swegemma==0.2.11`
- `adk-submission==0.2.13`
- `adk-eval-core==0.1.0`
- `google-adk==1.36.1`

The preinstalled `google-adk==2.7.1` was incompatible with `adk-submission`'s `<2.0` requirement and was replaced. Installation was performed offline with `--no-deps`; other dependency warnings were not blindly resolved.

### LiteLLM offline initialization

The initial `swegemma eval --help` / evaluator import timed out while LiteLLM attempted a remote model-cost-map request through `httpx` DNS/socket code. Setting the environment variable **before the subprocess/import** fixed it:

```python
import os
os.environ["LITELLM_LOCAL_MODEL_COST_MAP"] = "True"
```

With that variable supplied to the process environment:

- `from swegemma.evaluate import EvalConfig, Evaluator` succeeded.
- `swegemma eval --help` exited 0 and displayed the evaluator options.

### Local Gemma inference blocker

In the same notebook session:

- PyTorch was `2.11.0+cpu`; CUDA was false.
- Ports 8000, 8001, and 8080 were closed.
- No vLLM/Ollama/SGLang/Gemma server process was detected.
- No Gemma 4 31B checkpoint was found in `/kaggle/input` or the Hugging Face cache.
- The only SafeTensors files found were two sample LoRA adapters of about 0.21 MB each, not the base model.

Therefore the evaluator CLI and imports were ready, but **actual local Gemma task execution remained blocked**. The older smoke test without a model server returned a connection-refused error at `127.0.0.1:8000`; that is an environment/runtime failure, not a zero agent score.

### `pip check` warnings

`pip check` reported several missing Google Cloud / telemetry integrations and conflicts with preinstalled Kaggle packages (including aiplatform, opentelemetry, and starlette version ranges). The evaluator import and CLI help worked after the LiteLLM workaround. Do not install every wheel in the directory or downgrade unrelated packages unless a specific failing import proves it is required.

## Current gate

- Static package checks: available via `tools/validate_submission.py` and `tools/build_submission.py`.
- Evaluator package/CLI startup: passed in the 2026-11-13 Kaggle session after the LiteLLM setting.
- Local base model / endpoint: unavailable in that session.
- Real local Gemma inference: NOT RUN.
- Hosted Kaggle evaluation: separate from local preflight; record score and archive hash independently.

See `notebooks/mission12-current-runtime-preflight/` and `docs/2026-11-14-runtime-preflight.md`.
