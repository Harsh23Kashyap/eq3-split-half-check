# Ideas

## Candidates

1. Held-out check of Eq. 3: split each benchmark's tasks into two disjoint halves, score each model under a different scaffold on each half, and compare the observed correlation of model scores with Eq. 3 at n_i/2 and n_a = 1.
2. Estimator sensitivity: refit all 9 benchmarks with VB and with NUTS (numpyro) and count benchmarks whose Eq. 3 value moves by more than 0.15.
3. Held-out check of Eq. 4: the same split-half design but holding the scaffold fixed, so the system is the object.
4. Observed-scale coefficients: recompute Eqs. 3 and 4 on the probability scale and see whether the model versus system gap narrows.

## Novelty check

Not searched (quick depth). The closest paper already met in the reading is the source paper itself (arXiv 2610.00651v1): Appendix G.3 compares estimators, and Section 5 reports external ranking agreement, but neither tests Eq. 3 against an observed task-and-scaffold resample.

## Chosen hypothesis

Candidate 1. Mechanism: Eq. 3 says the error in a model's single-scaffold score comes from task-by-model, model-by-scaffold and residual variance, scaled by the design. If that decomposition is right, the observed correlation between a model's score on task half 1 under scaffold s1 and on task half 2 under scaffold s2 should equal Eq. 3 at n_i/2. Distinguishable outcomes: observed below prediction (Eq. 3 overstates ranking stability, for example because the latent scale or the VB split hides error), equal within plus or minus 0.15 (calibrated), or above prediction (the fit overstates model-by-scaffold variance).
