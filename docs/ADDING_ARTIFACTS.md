# Adding research and submission artifacts

## Register a submission candidate

```bash
python tools/register_artifact.py candidate /path/to/submission.zip \
  --candidate-id my-candidate \
  --notes "Describe exactly what changed" \
  --compile-status "NOT TESTED" \
  --inference-status "NOT TESTED"
```

Set compile, inference, and score fields only when those results were observed. The command copies the ZIP into `research/submission_archives/`, computes SHA-256, and appends a manifest row. It refuses to overwrite an existing file or register an identical ZIP hash twice.

## Register a research report

```bash
python tools/register_artifact.py report /path/to/report.md \
  --title "task failure analysis" --date 2026-11-14
```

Preserve source URLs, retrieval date, evidence tier, uncertainties, and the distinction between source fact and inference.

## Record a Kaggle result

Append a row to `evaluation/results/score_observations.csv` and preserve the corresponding screenshot or metadata export. Only fill `archive_sha256` when the exact uploaded archive can be linked to the result. Leave it blank and explain if the mapping is only chronological.

## Validate before committing

```bash
python tools/validate_submission.py
python tools/build_submission.py --output dist/submission.zip
python tools/check_repo.py
python -m unittest discover -s tests -v
```

These checks validate the local canonical payload, ZIP layout, manifest hashes, tests, and configured secret patterns. They do not replace the official Kaggle compiler, real Gemma inference, or a hosted score.
