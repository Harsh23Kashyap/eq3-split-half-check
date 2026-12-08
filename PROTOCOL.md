# Protocol: held-out check of the Eq. 3 model reliability prediction

## Status at registration

UNRUN; locally frozen on 2026-12-06 by `prt seal`. Nothing in the evaluation cohort has been fitted or split.

## Question

Does Eq. 3 of arXiv 2610.00651v1, evaluated at half the task count with one scaffold, predict the agreement actually observed between model scores on two disjoint task halves run under two different scaffolds?

## Hypothesis

Observed agreement is below the Eq. 3 prediction (pooled difference D < 0). Mechanism: Eq. 3 is defined on the latent logit scale and its variance split comes from a VB fit that can shrink model-by-scaffold variance, so it may overstate ranking stability on observed success rates. Alternatives: D within plus or minus 0.15 (calibrated) or D > 0.15 (prediction too pessimistic).

## Data

data/hal_response_matrix.csv, scaffold_eval commit e7ec464, sha256 3878c719e2bf0364aadfa40c1ba94ec39284d82b97e1a345bf254f479899c185.

## Evaluation cohort

Rule fixed now: benchmarks outside the development slice that have at least 8 models observed under 2 or more scaffolds. Counts (descriptive, logged in results/exposure-ledger.md): corebench_hard 21, gaia 13, onlinemind2web 10, scicode 10, scienceagentbench 6, usaco 1. Cohort: corebench_hard, gaia, onlinemind2web, scicode (4 of 9 benchmarks). Development slice used before the seal: assistantbench, swebench_verified_mini, taubench_airline.

## Methods

Per cohort benchmark: fit Eq. 2 with statsmodels BinomialBayesMixedGLM.fit_vb (src/gstudy.py); prediction P = Eq. 3 at n_i/2, n_a = 1. Observed: 200 random task splits (seed 20261206); per split, each eligible model gets 2 distinct scaffolds at random, score = logit((s + 0.5)/(n - s + 0.5)) on half 1 under scaffold 1 and half 2 under scaffold 2; R = mean Pearson r across splits (src/splithalf.py). Per-benchmark 95% interval from 500 bootstrap resamples of models (seed 7). d = R - P.

Mechanism check: in the same run, the variance components are saved; if D < -0.15, the share of MA in the Eq. 3 error term per benchmark is reported next to d, to see whether the misses track a small fitted MA.

## Control

The strongest equally informed reference is the Eq. 3 prediction itself from the same fit on the same data; the observed split-half agreement is the test. No other estimator is run.

## Primary endpoint

D = mean of d over the 4 cohort benchmarks, with 95% interval D plus or minus 1.96 x SE, SE = sqrt(sum of (per-benchmark half-width / 1.96)^2) / 4. Numerical target for the hypothesis: upper interval bound below -0.15.

## Analysis plan

- Independent unit: the benchmark (4). Models are clustered within benchmark; splits are not independent and are averaged, not counted.
- Discriminating-power check (development slice, results/dev/power_dev.json, 50 splits and 100 bootstrap resamples): per-benchmark interval half-widths 0.57 (assistantbench, 12 models) and 0.45 (taubench_airline, 13 models); swebench_verified_mini gave no estimate (2 eligible models). One benchmark cannot resolve a 0.15 difference, so the design was changed before the seal from a per-benchmark test to the pooled D, and the cohort rule excludes benchmarks with fewer than 8 eligible models. Expected pooled half-width with 4 benchmarks at about 0.5 each: about 0.25.
- Minimum detectable effect: about 0.25 at 95% with 4 benchmarks; precision floor: pooled half-width at most 0.30. All 4 cohort benchmarks are needed to clear it (3 gives about 0.29 to 0.33).
- Tie: interval inside plus or minus 0.15. Supported: upper bound below -0.15. Contradicted: lower bound above -0.15 and above zero outside the tie band. Anything else, or half-width above 0.30, is inconclusive.
- Discordant-pair floor: not applicable (continuous endpoint).
- Seeds: 20261206 for splits, 7 for the bootstrap.

## Secondary measures

Per-benchmark R, P and d with intervals; fitted variance components; fit time.

## Costs

Estimated under 30 minutes CPU through `prt heavy`, not measured.

## Rerun tolerance

A clean rerun with the same seeds must give D within 0.01 (VB is deterministic given data; the splits are seeded).

## Failure handling

A failed fit or a benchmark with fewer than 4 usable models in a split keeps its log; no refit with other settings without an AMENDMENT file and a new run directory. If fewer than 3 benchmarks yield an estimate, the result is inconclusive.

## Validation scope

The VB fit is not validated against NUTS here; the baseline showed Eq. 3 values off by up to 0.54 on 1 of 3 development benchmarks, so the result speaks to the VB Eq. 3 prediction only.

## Unrun

- The sealed extension: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- NUTS fits for the estimator control (not planned at quick depth).
