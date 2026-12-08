# Feasibility

- Machine: Apple laptop, CPU only. Python 3.12 through uv 0.11.31.
- Install used: `cd environment && uv sync --python 3.12` with environment/pyproject.toml; lockfile environment/uv.lock. Pins: numpy 2.2.6, pandas 2.2.3, scipy 1.15.3, statsmodels 0.14.4, pytest 8.3.5.
- Input: data/hal_response_matrix.csv from https://github.com/hardy-education/scaffold_eval at commit e7ec46439b68badb3f87e55230bcf128c76a992a, sha256 3878c719e2bf0364aadfa40c1ba94ec39284d82b97e1a345bf254f479899c185, read from the shared cache.
- Preflight: 7 of 7 tests pass (tests/test_core.py). Baseline VB fits on 3 development benchmarks took 4.8 s, 55.6 s and 59.8 s.
- Cost estimate for the sealed run (unrun): 4 benchmark fits at about 1 to 3 minutes each plus 200 splits and 500 bootstrap resamples each; estimated under 30 minutes, not measured.
- Not feasible here: the authors' R and CmdStan pipeline (R not installed) and the pooled Eq. 6 fit.
