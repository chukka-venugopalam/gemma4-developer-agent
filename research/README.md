# Submission archive policy

- `historical/` contains immutable older payloads, including the exact baseline payload associated with the best observed 0.20 score.
- `experiments/2026-11/` contains the recent isolated configuration and prompt variants (B1, B2, I01, I02, T01, T02, NT01, NT02).
- `manifest.csv` records bytes, SHA-256, validation/inference status, score observations, and attribution caveats.
- Never rename or overwrite an archived candidate in place. Register a new file and new row.
- A score screenshot without a submission ID or archive hash is an observation; do not claim an exact candidate mapping.
- `submission/` is restored to the four-file 0.20 baseline. Research candidate archives remain separate from the canonical build source.

## Latest November outcome

The latest 14-November Kaggle screenshot shows two newest 0.13 rows. They are chronology-associated with NT02 and NT01 respectively, but neither row includes a submission ID or ZIP hash. Keep the score values as screenshot observations, not hash-confirmed candidate results. The exact-hash-confirmed B2 and I02 outcomes remain 0.15 and 0.12.
