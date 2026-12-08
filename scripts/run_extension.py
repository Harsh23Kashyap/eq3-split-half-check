"""Sealed extension runner: Eq. 3 prediction at n_i/2 versus empirical cross-scaffold split-half r.

Refuses to start if the protocol seal is broken and refuses to overwrite an earlier run.
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, "../../toolkit")
import numpy as np  # noqa: E402
from prt import integrity  # noqa: E402
import gstudy  # noqa: E402
import splithalf  # noqa: E402

COHORT = ("corebench_hard", "gaia", "onlinemind2web", "scicode")
N_SPLITS, SPLIT_SEED, N_BOOT, BOOT_SEED = 200, 20261206, 500, 7
RUN_DIR = os.path.join(PKG, "results", "extension")


def preflight(pkg=PKG):
    problems = integrity.check_seal(pkg)
    if problems:
        raise SystemExit(f"seal check failed: {problems}")


def pooled(rows):
    """Mean of d over benchmarks; SE treats benchmarks as independent, per-benchmark SE from the bootstrap interval."""
    d = np.array([r["d"] for r in rows])
    half = np.array([(r["r_hi"] - r["r_lo"]) / 2 for r in rows])
    se = np.sqrt(np.sum((half / 1.96) ** 2)) / len(rows)
    return {"D": float(d.mean()), "D_lo": float(d.mean() - 1.96 * se), "D_hi": float(d.mean() + 1.96 * se),
            "half_width": float(1.96 * se)}


def main():
    preflight()
    df = gstudy.load()
    progress = os.path.join(RUN_DIR, "progress.jsonl")
    os.makedirs(RUN_DIR, exist_ok=True)
    out = integrity.open_new(os.path.join(RUN_DIR, "extension.json"))
    rows = []
    for b in COHORT:
        sub = df[df["benchmark"] == b].reset_index(drop=True)
        t0 = time.time()
        vc = gstudy.fit_benchmark(sub)
        n_i = sub["task"].nunique()
        pred = gstudy.model_reliability(vc, n_i / 2)
        ag = splithalf.agreement(sub, N_SPLITS, SPLIT_SEED, N_BOOT, BOOT_SEED)
        row = {"benchmark": b, "n_tasks": n_i, "vc": vc, "eq3_pred_half": pred, **ag, "d": ag["r_mean"] - pred,
               "seconds": round(time.time() - t0, 1)}
        rows.append(row)
        integrity.append_progress(progress, row)
    result = {"rows": rows, "pooled": pooled(rows)}
    json.dump(result, out, indent=1)
    out.close()
    with integrity.open_new(os.path.join(PKG, "results", "extension-run.json")) as f:
        json.dump({"ran": True, "exit_code": 0, "outputs": ["results/extension/extension.json"]}, f, indent=1)


if __name__ == "__main__":
    main()
