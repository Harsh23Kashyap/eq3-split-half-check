# Paper selection

Speed-first rule for this package: at most 2 candidates, take the first that passes the feasibility gate (CPU-only Apple laptop, free tools, pip or npm code, public data, primary experiment under 30 minutes including its clean rerun). Candidates were taken from the professor's recent arXiv record, preferring ones with a released artifact. Checked 2026-12-06.

## Candidate 1: Agent Evaluation Reliability: More Tasks Won't (Always) Fix An Agent Leaderboard

- Venue and year: arXiv 2610.00651v1, 30 Sep 2026; header says "Under review as a conference paper" (repo README says ICLR submission).
- Authors: Michael Hardy (Stanford), Ruhana Azam (University of Illinois Urbana-Champaign), Anka Reuel (Stanford), Mykel Kochenderfer (Stanford), Sanmi Koyejo (Stanford). Kochenderfer is author 4 of 5 and one of three marked "Senior Author". Affiliation verified on page 1 of the PDF.
- Open access: https://arxiv.org/abs/2610.00651v1
- Code: https://github.com/hardy-education/scaffold_eval at commit e7ec46439b68badb3f87e55230bcf128c76a992a. License: MIT (LICENSE file read; "Copyright (c) 2026 The Authors"). Language: R (brms on CmdStan, lme4).
- Data: data/hal_response_matrix.csv in the same repo, 29,923 binary rollouts over 9 HAL benchmarks, 54 models, 13 scaffolds; shipped under the repo's MIT license, taken from the public HAL leaderboard release (https://hal.cs.princeton.edu/). Harbor Index and external-validation CSVs are also included.
- Feasibility gate:
  - Authorship: pass.
  - Access: pass (arXiv PDF, 50 pages).
  - Artifact: pass with a reimplementation. The released code is R plus CmdStan, which compiles Stan models from source; R is not installed here. The mechanism (a Bernoulli-logit crossed random-effects model per benchmark, then the closed-form G-theory coefficients of Eqs. 3 to 5) is small enough to reimplement in Python with pip packages (numpy, scipy, and either statsmodels' variational Bayes mixed GLM or numpyro NUTS). The MIT code is read as reference only.
  - Data: pass (public, 5 MB, in the repo).
  - Compute fit: pass, estimated conservatively. The paper reports about 6.5 minutes per benchmark-level Stan fit on an Apple M1 Max (Appendix C.1.3), so 9 full NUTS fits would take about an hour and do not fit. A variational or Laplace fit of the same Eq. 2 model on 1,056 to 6,900 rows per benchmark should take seconds to a few minutes on CPU; full NUTS can be kept to 2 or 3 of the smaller benchmarks. The 5.5-hour pooled fit (Eq. 6) is out of scope.
  - Scale: the effect (system reliability 0.935 to 0.994 versus model reliability 0.148 to 0.841, Table 16) is per benchmark, so it shows at the full data size of each benchmark; no downscaling of data is needed.
  - Result: PASS.
- Substance scores: scientific value 22/30 (a clear, checkable claim about what leaderboards can support); centrality 12/25 (Kochenderfer is a senior author, but the topic is AI evaluation methodology rather than his core decision-making and safety-validation work); headroom 15/20 (the paper itself says estimators disagree, Appendix G.3, so estimator sensitivity is open); scale invariance 13/15; application and fit 7/10. Total 69/100.

## Candidate 2: Zono-Conformal Prediction: Zonotope-Based Uncertainty Quantification for Regression and Classification Tasks

- Venue and year: Journal of Machine Learning Research 26 (2025), arXiv 2508.11025v3.
- Authors: Laura Luetzow (TU Munich and Stanford Aeronautics and Astronautics), Michael Eichelbeck (TU Munich), Mykel J. Kochenderfer (Stanford), Matthias Althoff (TU Munich). Kochenderfer is author 3 of 4. Verified on page 1 of the PDF.
- Open access: https://arxiv.org/abs/2508.11025v3
- Code: the paper points to the CORA toolbox (https://tumcps.github.io/CORA/), which runs on MATLAB. License not checked: the gate stopped at the tool requirement.
- Feasibility gate: not evaluated past the artifact check, because candidate 1 passed first. MATLAB is a paid tool, so the released path fails the free-tools rule; only a reimplementation could pass.
- Substance scores: not scored (gate not completed).

## Chosen paper

Chosen paper: Agent Evaluation Reliability: More Tasks Won't (Always) Fix An Agent Leaderboard (arXiv 2610.00651v1). It was the first candidate to pass the gate. Its primary result, per-benchmark model versus system rank reliability (Eqs. 3 and 4, Figure 1, Table 16), runs on public data with pip tools in minutes when fitted with a fast approximate estimator. It is weaker on centrality to Kochenderfer's main field than a POMDP or stress-testing paper would be; that cost was accepted under the speed-first rule.
