# Findings: does Eq. 3 predict held-out ranking agreement?

Paper: Hardy, Azam, Reuel, Kochenderfer and Koyejo, "Agent Evaluation Reliability: More Tasks Won't (Always) Fix An Agent Leaderboard", arXiv 2610.00651v1. Data: the paper's released HAL response matrix (scaffold_eval commit e7ec464). Everything below is a Python reimplementation of the paper's Eq. 2 model fitted by variational Bayes (statsmodels), not the authors' R and Stan code.

## Primary result

Inconclusive by the sealed protocol rules. On 4 held-out benchmarks, observed agreement between model scores on two disjoint task halves, each run under a different scaffold, was on average 0.197 below the Eq. 3 prediction at half the task count: pooled D = -0.197, 95% interval -0.431 to 0.037 (half-width 0.234, under the 0.30 precision floor). The hypothesis needed the upper bound below -0.15, and it is 0.037. The interval also leaves the plus or minus 0.15 tie band, so this is not a tie, and its lower bound is below -0.15, so it is not a contradiction.

Per benchmark (prediction P from Eq. 3, observed split-half agreement R, d = R - P):

| Benchmark | Models | Tasks | P | R (95% interval) | d |
|---|---|---|---|---|---|
| corebench_hard | 21 | 45 | 0.879 | 0.598 (0.292 to 0.810) | -0.281 |
| gaia | 13 | 165 | 0.004 | -0.040 (-0.598 to 0.465) | -0.044 |
| onlinemind2web | 10 | 300 | 0.019 | 0.121 (-0.415 to 0.536) | 0.102 |
| scicode | 10 | 65 | 0.836 | 0.270 (-0.296 to 0.804) | -0.566 |

The independent unit is the benchmark, so n = 4. The two benchmarks where Eq. 3 predicted high reliability (corebench_hard, scicode) are the two largest misses.

## Control

The control is the Eq. 3 prediction itself from the same fit on the same data, which appears as P in every row. No second estimator was run.

## Baseline fidelity

On a 3-benchmark development slice (assistantbench, swebench_verified_mini, taubench_airline), the reimplementation kept the paper's ordering of Eq. 4 above Eq. 3, and Eq. 3 at most Eq. 8, on 3 of 3 benchmarks, but matched the paper's Eq. 3 values within 0.15 on only 1 of 3. On swebench_verified_mini the VB fit gave a model variance near zero and an Eq. 3 value of 0.005. Verdict: partial pass. The result above speaks to the VB Eq. 3 prediction, not to the paper's Stan estimates.

## Mechanism check

The protocol asked, if D < -0.15, for the share of the model-by-scaffold (MA) term in the Eq. 3 error. The shares were 0.105 (corebench_hard), 0.953 (gaia), 0.914 (onlinemind2web) and 0.408 (scicode). The two largest misses have the two smaller MA shares, which fits the idea that the prediction is too optimistic where the fit puts little variance on MA. With 4 benchmarks this is a pattern, not a test.

## What failed

The first run of the sealed script was killed by a 3600 s timeout in the driver, a limit not written in the protocol, after 2 of 4 benchmarks (corebench_hard 135.6 s, gaia 1870.7 s). Amendment 1, written before any result for the other two existed, ran onlinemind2web and scicode with the same sealed functions and seeds in a new run directory and pooled the 4 rows. No setting was changed.

## Checks

- A separate validator (standard library only, no imports from the analysis code) recomputed Eq. 3, d and the pooled D from the raw rows and the data file and passed. It rejected 8 of 8 planted corruptions. It does not recompute R or its bootstrap interval.
- A clean rerun of corebench_hard and scicode matched on 26 of 26 compared fields within 0.01 (largest absolute difference 1.7e-6).

## Limits

- n = 4 benchmarks; the interval is wide, and a real miss of about 0.2 could not be separated from zero.
- VB, not NUTS. The baseline showed VB Eq. 3 values can differ from the paper's by up to 0.54 on 1 of 3 benchmarks.
- On gaia and onlinemind2web, Eq. 3 predicted almost no reliability (0.004 and 0.019), so d there mostly measures noise around zero.
- The protocol's rerun rule (D within 0.01) is not yet checked, because only 2 of 4 benchmarks were rerun.

## Unrun

- Clean rerun of gaia and onlinemind2web (about 75 minutes), then a new comparison record for pooled D. Commands are in results/rerun.json under unrun.
- NUTS fits as an estimator control, not planned at this depth.
