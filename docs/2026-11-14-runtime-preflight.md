# Runtime preflight evidence — 13 November 2026

## Outcome

**Harness startup passed; local Gemma inference blocked.**

## Environment

| Check | Observed result |
|---|---|
| Python | 3.13.15 |
| PyTorch | 2.11.0+cpu |
| CUDA | False |
| GPU | None visible in this notebook session |
| Competition tasks | 129 |
| Snapshot archives | 129 `.tgz` files |
| Wheelhouse | 41 wheel files |
| `swegemma` | 0.2.11 installed |
| `adk-submission` | 0.2.13 installed |
| `adk-eval-core` | 0.1.0 installed |
| `google-adk` | 1.36.1 installed after replacing incompatible 2.7.1 |

## CLI initialization issue and resolution

The first CLI help attempt exceeded 30 seconds. The stack trace showed LiteLLM's `fetch_remote_model_cost_map()` waiting in an HTTP request / DNS resolution. Since the competition notebook was offline, this prevented `swegemma.evaluate` from importing.

Set this environment variable before the CLI subprocess or module import:

```python
import os
os.environ["LITELLM_LOCAL_MODEL_COST_MAP"] = "True"
```

With this variable passed to the process environment:

- `from swegemma.evaluate import EvalConfig, Evaluator` exited successfully.
- `swegemma eval --help` exited 0 and printed the expected options.

## Model runtime gate

- Ports 8000, 8001 and 8080 were closed.
- No vLLM, Ollama, SGLang, Gemma, or Uvicorn model server process was detected.
- No Gemma 4 31B base checkpoint was found under `/kaggle/input` or `/root/.cache/huggingface`.
- Two 0.21 MB sample LoRA adapter files were found, but these are not base model weights.

Therefore a real local Gemma task could not run. Do not interpret a connection error to `127.0.0.1:8000` as a zero-score model attempt.

## Dependency warnings

`pip check` reported missing Google Cloud and OpenTelemetry dependencies and version mismatches with packages preinstalled in Kaggle. The evaluator import and CLI help still passed after the LiteLLM local-cost-map setting. No full dependency reinstall was justified by the observed failure.

## Artifacts

- Notebook: `notebooks/mission12-current-runtime-preflight/Gemma4_Runtime_Evidence_Gate.ipynb`
- Kaggle diagnostic report expected at `/kaggle/working/gemma4_diagnostic_report.json`
- Run output and screenshots: `research/evidence/screenshots/2026-11/`
