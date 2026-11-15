# NT02 Selective Trace — Candidate Audit

- Candidate: `GEMMA4_TODAY_NT02_SELECTIVE_TRACE.zip`
- Candidate SHA-256: `d2d14de771f15adbd8e7c3b57f239e59a91ef60c2239d43dc7a8fa11681990b9`
- Candidate size: 2486 bytes
- Exact baseline: `ARM_A0_replicate_of_0.20.zip`
- Baseline SHA-256: `be1aa4472ac81dcf801d459743d2ec774a5e03153959129ba96913eec0895747`

## Change
Only `prompts/system.md` differs. The agent configuration, sampling configuration, and evaluation limits are byte-identical to the original 0.20 baseline.

NT01 broadly instructed the model to trace callers/callees for a wide set of behavior categories. NT02 makes this inspection optional and evidence-gated: only when the located function has multiple relevant call sites or the issue explicitly crosses a caller/callee boundary. It permits one exact-symbol search and one relevant caller OR callee range of at most 80 lines; isolated tasks skip it. The original early-edit and tool budgets remain intact.

## Unchanged runtime settings
- Model: `gemma-4-31b-it-qat-w4a16-ct`
- Tools: original six
- Sampling: temperature 1.0, top-p 0.95, top-k 64
- Output tokens: 8192
- Thinking budget: 4096; `include_thoughts: true`
- Tool calls: 28; maximum task time: 8 minutes; max turns: 80
- Command timeout: 240 seconds

## Validation
- ZIP integrity: PASS
- Required members: PASS
- Changed members: exactly `prompts/system.md`
- All runtime/configuration files byte-identical to baseline: PASS
- Agent benchmark: NOT RUN. The current Kaggle notebook has no Gemma base checkpoint or local inference server.

## Interpretation
This is a narrow, unbenchmarked experiment, not a predicted score improvement. NT01's 0.13 is one draw; the exact same baseline payload has previously scored 0.15, 0.17 and 0.20. NT02 tests whether optional evidence-gated integration inspection avoids unnecessary exploration while retaining a way to inspect genuine shared boundaries.

## Exact diff
```diff
--- baseline/prompts/system.md
+++ NT02/prompts/system.md
@@ -11,7 +11,7 @@
 ## 2. Locate in a few reads
 - Search once with `git grep -n "SPECIFIC_TOKEN" -- '*.py' | head -20`. Use the most specific identifier or error string from the issue.
 - Open only the matching region with `read_file`, at most 120 lines (`start_line` and `end_line`).
-- You may do one follow-up grep or read if the first hit only re-exports the symbol.
+- If the located function has multiple relevant call sites, or the issue explicitly crosses a caller/callee boundary, you may inspect one caller OR callee: run one exact-symbol grep and read one relevant range (up to 80 lines). Skip this for isolated changes.
 - Do not page through unrelated files. Do not read a whole file when a range will do.
 
 ## 3. Edit by tool call 12
```
