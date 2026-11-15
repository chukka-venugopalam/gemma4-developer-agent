# Updating an existing clone — 14 November 2026

The current repository package is a full working-tree update prepared from the user-provided repository archive. It preserves the existing `.git` directory and `origin` remote (`https://github.com/chukka-venugopalam/gemma4-developer-agent.git`). It does not push or commit on your behalf.

## Apply the update

1. Back up your current local working tree.
2. Extract the updated repository ZIP into a new folder first; do not overwrite an active working tree until you inspect it.
3. Confirm that `.git/config` still points to your intended GitHub repository.
4. Review `git status --short` and `git diff --stat`.
5. Run the checks below.
6. Commit and push only after reviewing the diff.

```bash
python tools/validate_submission.py
python tools/build_submission.py --output dist/submission.zip
python tools/check_repo.py
python -m pytest -q
python -m py_compile tools/*.py tests/*.py
git diff --check
```

## Commit and push

```bash
git add -A
git commit -m "Update Gemma 4 research, runtime gate and task analysis"
git push origin main
```

If you extract into a fresh directory rather than preserving the `.git` directory, clone the existing remote first and copy the updated working files into that clone. Do not run `git init` over an existing clone.

## What is canonical

`submission/` contains only the exact four-file original baseline payload associated with the best observed public score (0.20). All experimental candidates are preserved under `research/` and are not silently promoted.

## Validation boundary

The included checks validate repository integrity, archive hashes, static YAML/payload rules, and analysis scripts. They do not compile with Kaggle's live evaluator, launch Gemma, or predict a hosted leaderboard score. The 13-November runtime report documents why a real local Gemma inference run was blocked.
