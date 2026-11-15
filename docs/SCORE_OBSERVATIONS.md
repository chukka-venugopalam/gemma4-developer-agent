# Score observations and attribution

**Updated:** 2026-11-14

This file records user-supplied Kaggle screenshots and exact archive comparisons. A score row should only be attributed to an archive when the ZIP hash is known. Screenshot chronology alone is weaker evidence and is labelled as such.

## Highest observed result

The original four-file baseline payload (archive SHA-256 `be1aa4472ac81dcf801d459743d2ec774a5e03153959129ba96913eec0895747`) has been re-submitted with the same extracted members and observed at **0.15, 0.17, and 0.20** on separate runs. The 0.20 remains the best observed score, but it is not a stable per-run expectation.

## Hash-matched experiments

| Candidate | Changed factor | ZIP SHA-256 | Observed score | Attribution |
|---|---|---|---:|---|
| Original baseline / A0 | None | `be1aa4472ac81dcf801d459743d2ec774a5e03153959129ba96913eec0895747` | 0.15, 0.17, 0.20 (different runs) | Same extracted payload; repeated hosted observations |
| B2 | Thinking budget 4096 → 2048 | `4e1f0f10af06f3253da571cd2af90cae681a15ae5629c73b2ad5092391378d08` | 0.15 | Exact hash match to uploaded `score-0.15.zip` |
| I02 | Output tokens 8192 → 16384 | `42c9e301ad05b8c06aaf93eb17872302f2fbba4b8bcc888c4182d9f0fc493003` | 0.12 | Exact hash match to uploaded `score-0.12.zip` |

## Chronology-associated observations

- The NT01 navigation-trace prompt was followed by a 0.13 screenshot row.
- The NT02 selective-trace prompt was followed by the newest 0.13 screenshot row on 14 November.
- These two associations are chronological, not archive-hash verified; the Kaggle screen showed generic `submission.zip` labels without submission IDs.
- Other 0.17/0.18/0.12/0.13 rows in the November screenshots are retained as observations but are not assigned to specific archives without evidence.

## Interpretation

The score range observed for identical baseline payloads means a single submission cannot reliably isolate a small prompt/configuration effect. B2 and I02 are confirmed below the best baseline score, but the observations do not prove their settings caused the lower score. NT01/NT02 did not produce a visible improvement in their following screenshot rows; precise causal attribution remains unavailable.

Machine-readable records: `evaluation/results/score_observations.csv` and `evaluation/results/november_experiments.csv`. Screenshots are stored in `research/evidence/screenshots/2026-11/`.
