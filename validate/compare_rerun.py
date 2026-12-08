"""Compare the clean rerun rows (results/rerun/) with the sealed run rows by PROTOCOL.md's rerun rules.

Writes results/rerun.json (refuses to overwrite). Standard library only; does not import producer modules.
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COHORT = ["corebench_hard", "gaia", "onlinemind2web", "scicode"]
EXACT = ["n_tasks", "n_models"]
NUMERIC = ["vc/I", "vc/M", "vc/A", "vc/IM", "vc/IA", "vc/MA", "eq3_pred_half", "r_mean", "r_lo", "r_hi", "d"]
TOL = 0.01  # PROTOCOL.md: D within 0.01; applied here to every per-benchmark numeric field
RERUN_CMD = ("cd ../../toolkit && python3 -m prt heavy -- /usr/bin/env "
             "PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX={pkg}/results/rerun/empty-pycache PYTHONHASHSEED=0 "
             "{pkg}/environment/.venv/bin/python -B {pkg}/scripts/rerun_clean.py {bench}")


def get(row, path):
    for k in path.split("/"):
        row = row[k]
    return row


def main():
    out_path = os.path.join(PKG, "results", "rerun.json")
    if os.path.exists(out_path):
        raise SystemExit("results/rerun.json exists; the first rerun record is never edited")
    with open(os.path.join(PKG, "results/extension-a1/extension.json")) as f:
        sealed = {r["benchmark"]: r for r in json.load(f)["rows"]}
    rerun = {}
    prog = os.path.join(PKG, "results/rerun/progress.jsonl")
    with open(prog) as f:
        for line in f:
            if line.strip():
                r = json.loads(line)
                rerun[r["benchmark"]] = r
    done = [b for b in COHORT if b in rerun]
    missing = [b for b in COHORT if b not in rerun]
    diffs, compared = [], []
    for b in done:
        for k in EXACT:
            compared.append(f"{b}/{k}")
            if get(rerun[b], k) != get(sealed[b], k):
                diffs.append({"field": f"{b}/{k}", "sealed": get(sealed[b], k), "rerun": get(rerun[b], k), "rule": "exact"})
        for k in NUMERIC:
            compared.append(f"{b}/{k}")
            a, c = get(sealed[b], k), get(rerun[b], k)
            if abs(a - c) > TOL:
                diffs.append({"field": f"{b}/{k}", "sealed": a, "rerun": c, "rule": f"abs diff <= {TOL}"})
    max_abs = max((abs(get(sealed[b], k) - get(rerun[b], k)) for b in done for k in NUMERIC), default=None)
    rec = {
        "label": "clean rerun",
        "environment": "same locked environment (environment/.venv from environment/uv.lock, no rebuild); python -B, "
                       "PYTHONDONTWRITEBYTECODE=1, PYTHONPYCACHEPREFIX set to an empty directory so no stale bytecode "
                       "is read, PYTHONHASHSEED=0; new run directory results/rerun/",
        "commands": [RERUN_CMD.format(pkg=PKG, bench=" ".join(done))],
        "scope": f"{len(done)} of 4 cohort benchmarks rerun: {', '.join(done)}",
        "complete": not missing,
        "compared": compared,
        "excluded_fields": ["seconds"],
        "tolerances": {"exact": EXACT, "abs": {k: TOL for k in NUMERIC}},
        "max_abs_difference": max_abs,
        "pooled_D_compared": not missing,
        "matched": not diffs,
        "differences": diffs,
        "unrun": [RERUN_CMD.format(pkg=PKG, bench=b) for b in missing],
        "unrun_reason": "time box: gaia took 1870.7 s and onlinemind2web 2650.8 s in the sealed run; without them "
                        "the pooled D is not re-derived, so the D within 0.01 rule is not yet checked",
        "control": "the protocol's control is Eq. 3 from the same fit; it is rerun inside every row (eq3_pred_half)",
    }
    with open(out_path, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({k: rec[k] for k in ("scope", "matched", "max_abs_difference", "differences", "complete")}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
