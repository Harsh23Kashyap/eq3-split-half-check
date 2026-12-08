# Environment

1. Install uv (https://docs.astral.sh/uv/).
2. `cd environment && uv sync --python 3.12` (uses uv.lock).
3. Put hal_response_matrix.csv from hardy-education/scaffold_eval at commit e7ec464 where src/gstudy.py DATA points, or edit that path; check its sha256 against FEASIBILITY.md.
4. Tests: `environment/.venv/bin/python -m pytest -q tests` from the package root.
