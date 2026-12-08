# Baseline fidelity

Written 2026-12-06 before the baseline ran. The authors release no fitted outputs (outputs/ in the repo at commit e7ec464 holds only empty folders), so this is a small run of our own, on a development slice of 3 of the 9 benchmarks.

## Reported

Table 16 (page 39) of arXiv 2610.00651v1, posterior summaries from brms NUTS fits of Eq. 2:

| Benchmark | Eq. 8 ceiling | Eq. 3 model | Eq. 4 system |
|---|---|---|---|
| AssistantBench | 0.210 | 0.182 | 0.935 |
| SWE-bench Verified Mini | 0.552 | 0.543 | 0.993 |
| TAU-bench Airline | 0.669 | 0.572 | 0.944 |

The ordering the paper reports on all 9 of 9 benchmarks: Eq. 4 system reliability is above Eq. 3 model reliability, and Eq. 3 is at or below the Eq. 8 ceiling.

## Ours

- Estimator: mean-field variational Bayes (statsmodels 0.14.4 BinomialBayesMixedGLM.fit_vb) on the same Eq. 2 random-effects structure, instead of brms NUTS with Student-t priors on group SDs. Our prior is Gaussian with SD 1 on each log SD.
- Point summary: reliability is computed once from exp(2 x posterior mean log SD), not per posterior draw then summarized.
- Design: n_i = observed task count, n_a = 1, residual fixed at pi^2/3 (as in the paper).
- Slice: assistantbench, swebench_verified_mini, taubench_airline, the 3 benchmarks used for development only.

## Tolerance

- Ordering (primary fidelity check): Eq. 4 above Eq. 3 and Eq. 3 at or below Eq. 8 on 3 of 3 benchmarks. Anything less is a fidelity failure.
- Values: each Eq. 4 within 0.05 of Table 16; each Eq. 3 and Eq. 8 within 0.15, a wider band because the paper (Appendix G.3) reports that point estimators shrink scaffold variance in unbalanced designs. Values outside the band are recorded, not hidden, and a value miss with the ordering intact is a partial pass.

## Verdict

Filled after the run, below.

Run 2026-12-06 (actual local execution, log results/baseline_dev.log, output results/baseline/baseline_dev.json; fit times 4.8 s, 55.6 s, 59.8 s).

| Benchmark | Eq. 8 ours (paper) | Eq. 3 ours (paper) | Eq. 4 ours (paper) |
|---|---|---|---|
| AssistantBench | 0.251 (0.210) | 0.206 (0.182) | 0.853 (0.935) |
| SWE-bench Verified Mini | 0.005 (0.552) | 0.005 (0.543) | 0.990 (0.993) |
| TAU-bench Airline | 0.915 (0.669) | 0.752 (0.572) | 0.908 (0.944) |

- Ordering: Eq. 4 above Eq. 3, and Eq. 3 at or below Eq. 8, on 3 of 3 benchmarks. Within tolerance.
- Eq. 4 values: 2 of 3 within 0.05 (AssistantBench misses by 0.082).
- Eq. 3 values: 1 of 3 within 0.15. SWE-bench Verified Mini misses by 0.538: the VB fit put the model variance near zero (0.020) and the model-by-scaffold variance at 4.18, the collapse Appendix G.3 describes for point estimators; only 2 of 24 models there run under both scaffolds, so the split is weakly identified. TAU-bench Airline misses by 0.180 in the other direction.
- Verdict: partial pass. The paper's ordering reproduces; the model-reliability values do not, under this estimator. Decision: keep VB for the extension, because the extension tests the VB Eq. 3 prediction itself against held-out data, and state that the predicted values are VB values, not the paper's NUTS values.
