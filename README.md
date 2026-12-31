# Does Eq. 3 predict held-out ranking agreement? A split-half check of agent evaluation reliability

[Open the interactive study](https://harsh23kashyap.github.io/eq3-split-half-check/)

This repository checks one prediction from Hardy, Azam, Reuel, Kochenderfer and Koyejo, "Agent Evaluation Reliability: More Tasks Won't (Always) Fix An Agent Leaderboard" (arXiv 2610.00651v1). The paper fits a generalizability-theory model to agent benchmark results and gives Eq. 3, a closed-form reliability for model rankings. We reimplement the Eq. 2 model in Python, fit it by variational Bayes (statsmodels), and test Eq. 3 against agreement we can observe directly.

## Question

On benchmarks held out from development, does the Eq. 3 reliability at half the task count match the observed agreement of model scores between two disjoint task halves, each run under a different scaffold?

## Finding

Inconclusive by the sealed protocol rules. On 4 held-out benchmarks, observed split-half agreement averaged 0.197 below the Eq. 3 prediction: pooled D = -0.197, 95% interval -0.431 to 0.037 (half-width 0.234). The hypothesis needed the upper bound below -0.15; it is 0.037. The interval is not inside the plus or minus 0.15 tie band, and its lower bound is below -0.15, so the result is neither a tie nor a contradiction.

The control is the Eq. 3 prediction P from the same fit on the same data. Per benchmark (d = R - P):

| Benchmark | Models | Tasks | P | R (95% interval) | d |
|---|---|---|---|---|---|
| corebench_hard | 21 | 45 | 0.879 | 0.598 (0.292 to 0.810) | -0.281 |
| gaia | 13 | 165 | 0.004 | -0.040 (-0.598 to 0.465) | -0.044 |
| onlinemind2web | 10 | 300 | 0.019 | 0.121 (-0.415 to 0.536) | 0.102 |
| scicode | 10 | 65 | 0.836 | 0.270 (-0.296 to 0.804) | -0.566 |

The independent unit is the benchmark, so n = 4. The 2 largest misses are on the 2 benchmarks where Eq. 3 predicted high reliability.

## What was reproduced, extended and built

- Reproduced (partial pass): on 3 development benchmarks (assistantbench, swebench_verified_mini, taubench_airline) the reimplementation kept the paper's ordering of Eq. 4 above Eq. 3, and Eq. 3 at most Eq. 8, on 3 of 3, and matched the paper's Eq. 3 values within 0.15 on 1 of 3. On swebench_verified_mini the VB fit put model variance near zero (Eq. 3 of 0.005 against 0.543 in the paper). See BASELINE_FIDELITY.md.
- Extended and measured: the split-half check above, sealed in PROTOCOL.md before it ran, with one amendment (AMENDMENT-1.md) after a driver timeout stopped the first run at 2 of 4 benchmarks. No setting was changed.
- Application: the site in website/ lets a reader pick a benchmark, compare it with a second one, and download a check record that website/tools/check_export.py verifies.

## Install and run

Python 3.12 and uv (see environment/README.md):

```
cd environment && uv sync --python 3.12 && cd ..
environment/.venv/bin/python -m pytest -q tests
```

The fits read data/hal_response_matrix.csv from hardy-education/scaffold_eval at commit e7ec46439b68badb3f87e55230bcf128c76a992a (sha256 3878c719e2bf0364aadfa40c1ba94ec39284d82b97e1a345bf254f479899c185). The path is set as DATA in src/gstudy.py and validate/validate_extension.py.

- Validator: validate/validate_extension.py recomputes Eq. 3, d and pooled D from the raw rows using the standard library only. It writes results/extension-validation.json and refuses to overwrite it.
- Rerun: scripts/rerun_clean.py <benchmark> refits one benchmark into results/rerun/; validate/compare_rerun.py compares rerun rows with the sealed rows.
- Site: `cd website && npm ci && npm run build && npm run check`, then `npm run preview` (binds 127.0.0.1). SITE_BASE sets the base path.

## Evidence labels

- Extension rows and pooled D: actual local execution, locally frozen (PROTOCOL.md sealed in results/freeze.json).
- Validator result: separately implemented local validation (passed; 8 of 8 planted corruptions rejected; R and its bootstrap interval are not recomputed by it).
- corebench_hard and scicode: clean rerun, 26 of 26 compared fields within 0.01.
- gaia and onlinemind2web rerun: unrun.
- Site: locally QA checked (39 of 39 checks); awaiting deployment.

## Limits

- n = 4 benchmarks; a real miss of about 0.2 cannot be separated from zero with this interval.
- VB, not the paper's Stan NUTS fits; the baseline showed VB Eq. 3 values can differ from the paper's by up to 0.54 on 1 of 3 benchmarks. The result is about the VB Eq. 3 prediction.
- On gaia and onlinemind2web Eq. 3 predicted almost no reliability (0.004 and 0.019), so d there mostly measures noise around zero.
- The protocol's rerun rule (pooled D within 0.01) is not yet checked, because 2 of 4 benchmarks were rerun.

## Licenses and credits

Our code is MIT (LICENSE). The data and the paper's reference code come from hardy-education/scaffold_eval (MIT); no upstream code is copied. See THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md.

Written with AI assistance; every number comes from files in results/. This is an independent check, not affiliated with or endorsed by the paper's authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
