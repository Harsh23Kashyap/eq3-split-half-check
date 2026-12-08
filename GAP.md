# Gap

## Demonstrated

On 29,923 binary HAL rollouts (9 benchmarks, 54 models, 13 scaffolds, 2 or 3 scaffolds per benchmark), the paper fits a crossed random-effects logit model per benchmark (Eq. 2, brms NUTS) and reports that system reliability (Eq. 4) is 0.935 to 0.994 while model reliability with one scaffold (Eq. 3) is 0.148 to 0.841 (Table 16). Assumptions: Gaussian random effects, residual fixed at pi^2/3 on the latent logit scale, tasks and scaffolds treated as random samples from their universes.

## Reproducible here

The Eq. 2 structure and Eqs. 3, 4 and 8 run in Python on the released CSV in about 1 minute per benchmark with a variational Bayes fit. The R plus CmdStan pipeline and the 5.5 hour pooled fit (Eq. 6) are not run.

## Weakness

Eq. 3 is a prediction: how well model rankings would agree if tasks and the scaffold were resampled. The paper reports the coefficient but does not test it against an observed resample of the data. It is defined on the latent logit scale, while a leaderboard compares observed success rates, and Appendix G.3 says estimators disagree on the variance split. Whether Eq. 3 matches the agreement one actually sees between two disjoint task halves run under two different scaffolds is open.

## Prior work

Not searched (quick depth). In the paper itself, Appendix G.3 compares estimators but on the coefficients, not against held-out agreement; external validation (Table 3) compares pooled rankings with outside leaderboards, a different question.

## Outcomes

- Useful: the pooled difference between observed split-half agreement and the Eq. 3 prediction is resolved (95% interval half-width at most 0.30) and either contains 0 within the tie margin or excludes it.
- Tie: the interval sits inside plus or minus 0.15 of zero, so Eq. 3 is calibrated at this resolution.
- Failure: the interval is wider than 0.30, or fewer than 3 cohort benchmarks yield an estimate; reported as inconclusive.
