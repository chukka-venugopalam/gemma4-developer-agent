# FastAPI dependency pipeline — reference-patch analysis

This document records the user-run analysis of task reference patches and eight base-commit snapshots on 13–14 November 2026.

## Repeatedly touched implementation points

`fastapi/dependencies/utils.py` appeared in 27 reference source patches. AST overlap against the corresponding base snapshots most often mapped hunks to:

1. `get_dependant` — 8 tasks.
2. `analyze_param` — 6 tasks.
3. `request_params_to_args` — 5 tasks.
4. `_extract_form_body` — 5 tasks.
5. `_validate_value_with_model_field` — 3 tasks.
6. `get_typed_return_annotation` — 3 tasks.
7. `get_parameterless_sub_dependant` — 3 tasks.

Eleven hunk groups were module-level or could not be resolved to one definition.

## Static caller path observed

The recurring call-site structure is consistent with this high-level path:

```text
routing / route construction
        |
        v
get_dependant() ------> analyze_param()
        |
        v
solve_dependencies()
        |
        v
request_params_to_args() ---> _validate_value_with_model_field()

request_body_to_args() ------> _extract_form_body()
```

The user-run AST scan yielded 160 call-site occurrences across eight selected snapshots. The most frequent edge was `solve_dependencies -> request_params_to_args` (32 occurrences). The full top-edge table is in `research/analysis/2026-11-14/fastapi_dependency_caller_edges_top.csv`.

## Task examples inspected

| Task | Reference behavior |
|---|---|
| `fastapi_14262` | Dependency scopes; request/function cleanup timing; `get_dependant`, `solve_dependencies` |
| `fastapi_14419` | Dependency cache behavior and OAuth scope propagation |
| `fastapi_14459` | OAuth2 scope inheritance and OpenAPI flattening |
| `fastapi_13920` | PEP 695 `TypeAliasType` support during parameter analysis |
| `fastapi_14356` | Preserve repeated query/header/cookie values when mapping extra parameters |
| `fastapi_14371` | Use validation aliases consistently through query, body, and request parameter processing |
| `fastapi_14583` / `fastapi_14605` | Pydantic v1 deprecation warnings and warning category |
| `fastapi_14479` | Better error message for unsupported query parameter annotation types |

## Important limits

- The patch and test fields are supplied reference artifacts, not Gemma-generated output.
- AST hunk mapping is approximate: it maps original-side line ranges to the smallest overlapping function/class definition.
- Caller counts are code occurrences, not unique tasks, and were aggregated across selected snapshots.
- This analysis suggests connected implementation surfaces worth inspecting; it does not prove that Gemma's 0.13 submissions failed because of navigation.
- NT01 and NT02 added caller-tracing prompt instructions but were followed by 0.13 screenshot rows. The archive-to-submission mapping is chronology-only. Do not infer causal harm or generalize from these two observations.

## Decision

Keep this knowledge in research documentation. Do not hard-code FastAPI function names into the global prompt. A future navigation change should be evaluated only after actual Gemma tool traces identify a relevant localization or context-selection failure.
