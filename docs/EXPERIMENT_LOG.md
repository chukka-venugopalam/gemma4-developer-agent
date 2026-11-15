# Experiment Log

Updated 2026-11-14. Scores without exact archive-hash linkage are explicitly labelled as inferred or unknown.

| ID | Change | ZIP SHA-256 | Observed result | Decision |
|---|---|---|---|---|
| BASE-020 / A0 | Exact original baseline, no change | `be1aa4472ac81dcf801d459743d2ec774a5e03153959129ba96913eec0895747` | 0.15 / 0.17 / 0.20 on separate identical-payload runs | Preserve as control and best observed configuration |
| B1 | Turns 80→100 and command timeout 240→300 | `8f8ada52d1bb2d866a162bf96abeec81edef712a775463d15d3ff2a994a86823` | Unknown | Two factors changed together; not a clean ablation |
| B2 | Thinking budget 4096→2048 | `4e1f0f10af06f3253da571cd2af90cae681a15ae5629c73b2ad5092391378d08` | 0.15, exact hash match | Do not adopt |
| I02 | Output tokens 8192→16384 | `42c9e301ad05b8c06aaf93eb17872302f2fbba4b8bcc888c4182d9f0fc493003` | 0.12, exact hash match | Do not adopt |
| I01 | Harness-aware prompt cleanup | `268cb50f9d5fc10dea949b36cae6735b9132d0664868e7d4b1c09a465de29c88` | Unknown | No exact score mapping |
| T01 | Command timeout 240→300 only | `e898d8e612775bfc6ff7fb4e30ebaddf034bd691545204404724d118dbd5ae03` | Unknown | No exact score mapping |
| T02 | Temperature 1.0→0.2 only | `80e17f535bc78453c987e2dafe945a0c3ee5d948c02116838a6938ea5bfea2fc` | Unknown in supplied archive-linked evidence | No proven benefit |
| NT01 | Expanded/mandatory caller-navigation prompt | `66047491c144a406577e1c3c76a98928d01505a68edf675b36de82508d2c319f` | 0.13 chronology-associated | Likely too much extra exploration; no hash-level score proof |
| NT02 | Selective/conditional caller-navigation prompt | `d2d14de771f15adbd8e7c3b57f239e59a91ef60c2239d43dc7a8fa11681990b9` | 0.13 chronology-associated | No visible gain; preserve as a negative/neutral experiment, not a cause claim |

## Operating rule

No experiment is promoted to the canonical submission without: (1) an exact source diff, (2) static validation, (3) current-harness preflight, (4) genuine inference traces where possible, and (5) an accurately mapped hosted score. Do not combine multiple changes unless a preceding isolated experiment supports each one.
