# validate

Standard library only; neither script imports the analysis code.

- validate_extension.py: recomputes data sha256, cohort, row identity, Eq. 3 at n_i/2, d and pooled D, and runs 8 planted corruptions. Writes results/extension-validation.json and refuses to overwrite it.
- compare_rerun.py: compares results/rerun/ rows with the sealed rows (tolerance 0.01). Writes results/rerun.json and refuses to overwrite it.
