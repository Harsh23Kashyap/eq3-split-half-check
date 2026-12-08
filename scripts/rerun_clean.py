"""Clean rerun: cohort benchmarks through the sealed functions unchanged, into results/rerun/<benchmark>.json."""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import run_extension as rx  # noqa: E402

RUN_DIR = os.path.join(PKG, "results", "rerun")


def run(b, df):
    if b not in rx.COHORT:
        raise SystemExit(f"{b} is not in the sealed cohort")
    sub = df[df["benchmark"] == b].reset_index(drop=True)
    out = rx.integrity.open_new(os.path.join(RUN_DIR, f"{b}.json"))
    t0 = time.time()
    vc = rx.gstudy.fit_benchmark(sub)
    n_i = sub["task"].nunique()
    pred = rx.gstudy.model_reliability(vc, n_i / 2)
    ag = rx.splithalf.agreement(sub, rx.N_SPLITS, rx.SPLIT_SEED, rx.N_BOOT, rx.BOOT_SEED)
    row = {"benchmark": b, "n_tasks": n_i, "vc": vc, "eq3_pred_half": pred, **ag, "d": ag["r_mean"] - pred,
           "seconds": round(time.time() - t0, 1)}
    json.dump(row, out, indent=1)
    out.close()
    rx.integrity.append_progress(os.path.join(RUN_DIR, "progress.jsonl"), row)


if __name__ == "__main__":
    rx.preflight()
    data = rx.gstudy.load()
    for name in sys.argv[1:]:
        run(name, data)
