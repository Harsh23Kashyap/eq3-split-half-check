# Amendment 1: finish the sealed run after a driver timeout

Written 2026-12-06, after attempt 1 and before any result for onlinemind2web or scicode existed.

## What happened

Attempt 1 ran `scripts/run_extension.py` unchanged inside one receipt (`scripts/drive_extension.py`, not sealed). The driver set a 3600 s timeout on that call, which is not in PROTOCOL.md (the protocol only estimated cost at under 30 minutes, not measured). The call was killed at 3600.03 s. Kept outputs: `results/extension/progress.jsonl` (2 of 4 rows: corebench_hard 135.6 s, gaia 1870.7 s), the empty `results/extension/extension.json`, and the receipt `results/extension/receipts/run_extension.json.gz`. No pooled D was computed.

## Change

- New run directory: `results/extension-a1/`.
- Only the two benchmarks without a row are run: onlinemind2web and scicode, one receipt each, timeout 6 hours each.
- Each per-benchmark computation uses the sealed functions unchanged (`gstudy.fit_benchmark`, `gstudy.model_reliability`, `splithalf.agreement`, `run_extension.pooled`, `run_extension.preflight`) with the sealed constants (200 splits, seed 20261206; 500 bootstrap resamples, seed 7). Both seeds are reset per benchmark inside the sealed code, so a benchmark's row does not depend on which benchmarks ran before it.
- The pooled endpoint D combines the 2 rows kept from attempt 1 with the 2 new rows, exactly as `run_extension.pooled` does.

## What does not change

Question, hypothesis, cohort, methods, primary endpoint, decision rules, seeds and every sealed file.

## Risk

If the rerun tolerance check later reruns all 4 benchmarks and the attempt 1 rows differ by more than 0.01 in D, that is reported as a non-match, not hidden.
