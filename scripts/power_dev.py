"""Discriminating-power check on the development slice only (pre-seal)."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import gstudy  # noqa: E402
import splithalf  # noqa: E402

HERE = os.path.dirname(__file__)
BASE = os.path.join(HERE, "..", "results", "baseline", "baseline_dev.json")
OUT = os.path.join(HERE, "..", "results", "dev", "power_dev.json")


def main():
    df = gstudy.load()
    rows = []
    for rec in json.load(open(BASE)):
        sub = df[df["benchmark"] == rec["benchmark"]]
        ag = splithalf.agreement(sub, n_splits=50, seed=1, n_boot=100, boot_seed=2)
        pred = gstudy.model_reliability(rec["vc"], rec["n_tasks"] / 2)
        rows.append({"benchmark": rec["benchmark"], "eq3_pred_half": pred, **ag,
                     "ci_half_width": (ag["r_hi"] - ag["r_lo"]) / 2})
        print(json.dumps(rows[-1]))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "x") as f:
        json.dump(rows, f, indent=1)


if __name__ == "__main__":
    main()
