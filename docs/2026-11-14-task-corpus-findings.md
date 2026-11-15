# Task-corpus and repository-structure findings

**Source:** user-run analysis of the official 129-row `tasks.jsonl`, its `patch` / `test_patch` fields, and 129 `.tgz` base snapshots in Kaggle. These are reference data, not model execution traces.

## Dataset composition

| Repository | Tasks | Mean source files | Mean additions | Mean deletions | Mean test files |
|---|---:|---:|---:|---:|---:|
| FastAPI | 67 | 2.46 | 72.39 | 42.46 | 3.15 |
| Rich | 48 | 1.90 | 269.04 | 18.15 | 1.19 |
| Requests | 13 | 1.15 | 4.62 | 2.23 | 1.00 |
| HTTPX | 1 | 7.00 | 57.00 | 22.00 | 1.00 |

- 91 single-file tasks; 38 multi-file tasks.
- All 129 tasks have a `patch` and `test_patch` field.
- Parsed source patches showed zero additions/deletions of whole files in this run. This describes the extracted reference patch representation; it does not mean the task never asks for new file creation in another dataset version.

## Patch-size outlier

`rich_3930` changes 26 source files with 12,170 added and 544 deleted lines, largely Unicode grapheme-width data. For Rich tasks, added-line median is 5; mean is 269.04. Excluding `rich_3930`, the mean is 15.83. A global strategy based on the mean patch size would therefore be misleading.

## Repeatedly modified files

The analysis reported 138 unique modified source files and 38 files touched by multiple tasks. The highest counts:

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
| `src/requests/utils.py` | 5 |
| `rich/segment.py` | 5 |
| `rich/markdown.py` | 5 |
| `fastapi/params.py` | 5 |

The console output states 38 shared files. The saved text excerpt enumerates 37 paths unambiguously; one path was not recoverable into the checked-in CSV. The summary count is preserved as reported, rather than inventing the missing path.

## FastAPI dependency hot spot

`fastapi/dependencies/utils.py` was changed by 27 tasks. AST hunk mapping found these most common definitions:

| Symbol | Tasks |
|---|---:|
| `get_dependant` | 8 |
| `analyze_param` | 6 |
| `request_params_to_args` | 5 |
| `_extract_form_body` | 5 |
| `_validate_value_with_model_field` | 3 |
| `get_typed_return_annotation` | 3 |
| `get_parameterless_sub_dependant` | 3 |

Eleven hunk groups were at module level or could not be resolved to one function definition.

A static AST scan across eight selected snapshots emitted 160 call-site rows. Frequent edges included:

- `solve_dependencies -> request_params_to_args` (32 occurrences)
- `request_params_to_args -> _validate_value_with_model_field` (16)
- `request_body_to_args -> _validate_value_with_model_field` (16)
- `app -> solve_dependencies` in `fastapi/routing.py` (16)
- routing `__init__ -> get_dependant` (16)

These counts are static call occurrences across the selected snapshot files, not unique task counts and not observed Gemma tool behavior.

## Multi-file families and dependency examples

The 38 multi-file reference tasks split into FastAPI 24, Rich 11, Requests 2 and HTTPX 1. Selected FastAPI cases were inspected at patch/test level:

- `fastapi_14262` and `fastapi_14419`: dependency scopes and caching.
- `fastapi_14459`: OAuth2 scope inheritance and OpenAPI flattening.
- `fastapi_13920`: PEP 695 `TypeAliasType` handling during parameter analysis.
- `fastapi_14356`: preserving repeated query/header/cookie values for extra parameters.
- `fastapi_14371`: consistent validation-alias handling across parameter/body paths.
- `fastapi_14583` and `fastapi_14605`: Pydantic v1 deprecation warning behavior.
- `fastapi_14479`: clearer invalid query-parameter annotation error.

A second AST scan over eight selected base snapshots produced 160 call-site occurrences. The largest aggregate edge was `solve_dependencies -> request_params_to_args` (32 occurrences), followed by two parameter-validation edges (16 occurrences each). See `docs/DEPENDENCY_PIPELINE_ANALYSIS.md` and the top-edge CSV.

## Interpretation

The reference corpus suggests dependency construction, route wiring, parameter parsing and validation are connected areas worth instrumenting. It does **not** demonstrate that Gemma's 0.13 result came from navigation failure. The next research step is to capture Gemma's own tool traces and classify its first real failure before adding generic navigation instructions.

## Reproducibility

Run `tools/analyze_task_corpus.py` against the official mounted `tasks.jsonl` and `snapshots/`. Its output schema is documented in `research/analysis/2026-11-14/README.md`.
