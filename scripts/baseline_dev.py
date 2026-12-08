"""Baseline on the development slice: VB fit, then Eqs. 3, 4, 8 at the observed task count, n_a = 1."""
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import gstudy  # noqa: E402

DEV = ("assistantbench", "swebench_verified_mini", "taubench_airline")
OUT = os.path.join(os.path.dirname(__file__), "..", "results", "baseline", "baseline_dev.json")


def main():
    df = gstudy.load()
    rows = []
    for b in DEV:
        sub = df[df["benchmark"] == b].reset_index(drop=True)
        t0 = time.time()
        vc = gstudy.fit_benchmark(sub)
        n_i = sub["task"].nunique()
        rows.append({"benchmark": b, "n_rows": len(sub), "n_tasks": n_i, "vc": vc,
                     "eq3_model": gstudy.model_reliability(vc, n_i), "eq4_system": gstudy.system_reliability(vc, n_i),
                     "eq8_ceiling": gstudy.ceiling(vc), "fit_seconds": round(time.time() - t0, 2)})
        print(json.dumps(rows[-1]))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "x") as f:
        json.dump(rows, f, indent=1)


if __name__ == "__main__":
    main()
