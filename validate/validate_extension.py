"""Independent validator for the sealed extension (PROTOCOL.md plus AMENDMENT-1.md).

Uses only the standard library, the raw outputs, the data file, PROTOCOL.md and the paper's Eq. 3:
rel_M = s2_M / (s2_M + s2_IM/n_i + s2_MA/n_a + s2_IMA,e/(n_i n_a)), with s2_IMA,e = pi^2/3 on the logit scale.
Writes results/extension-validation.json (refuses to overwrite).
"""
import copy
import csv
import hashlib
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = "../../cache/repos/scaffold_eval/data/hal_response_matrix.csv"
DATA_SHA = "3878c719e2bf0364aadfa40c1ba94ec39284d82b97e1a345bf254f479899c185"
COHORT = ["corebench_hard", "gaia", "onlinemind2web", "scicode"]
DEV = {"assistantbench", "swebench_verified_mini", "taubench_airline"}
COHORT_COUNTS = {"corebench_hard": 21, "gaia": 13, "onlinemind2web": 10, "scicode": 10}
FROM_ATTEMPT1 = {"corebench_hard", "gaia"}
INPUTS = ["results/extension-a1/extension.json", "results/extension-a1/progress.jsonl",
          "results/extension/progress.jsonl", "results/extension-a1/onlinemind2web.json",
          "results/extension-a1/scicode.json", "PROTOCOL.md", "AMENDMENT-1.md"]
TOL = 1e-9
OUT = os.path.join(PKG, "results", "extension-validation.json")
RESIDUAL = math.pi ** 2 / 3


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def jsonl(path):
    with open(os.path.join(PKG, path)) as f:
        return [json.loads(line) for line in f if line.strip()]


def data_counts():
    tasks, scaf = {}, {}
    with open(DATA, newline="") as f:
        for r in csv.DictReader(f):
            b = r["benchmark"]
            tasks.setdefault(b, set()).add(r["task_id"])
            scaf.setdefault(b, {}).setdefault(r["model_name"], set()).add(r["agent_name"])
    eligible = {b: sum(1 for s in m.values() if len(s) >= 2) for b, m in scaf.items()}
    return {b: len(t) for b, t in tasks.items()}, eligible


def eq3(vc, n_i, n_a=1):
    err = vc["IM"] / n_i + vc["MA"] / n_a + RESIDUAL / (n_i * n_a)
    return vc["M"] / (vc["M"] + err)


def pooled(rows):
    d = [r["d"] for r in rows]
    half = [(r["r_hi"] - r["r_lo"]) / 2 for r in rows]
    se = math.sqrt(sum((h / 1.96) ** 2 for h in half)) / len(rows)
    m = sum(d) / len(d)
    return {"D": m, "D_lo": m - 1.96 * se, "D_hi": m + 1.96 * se, "half_width": 1.96 * se}


def verdict(p):
    if p["half_width"] > 0.30:
        return "inconclusive"
    if p["D_hi"] < -0.15:
        return "supported"
    if -0.15 <= p["D_lo"] and p["D_hi"] <= 0.15:
        return "tie"
    if p["D_lo"] > 0.15:
        return "contradicted"
    return "inconclusive"


def close(a, b):
    return abs(a - b) <= TOL


def check(result, raw, n_tasks, n_elig):
    """Return a list of (name, ok, detail). raw holds the per-benchmark source rows."""
    out = []
    rows = result.get("rows", [])
    names = [r.get("benchmark") for r in rows]
    out.append(("cohort membership and order equal PROTOCOL.md", names == COHORT, str(names)))
    out.append(("no development-slice benchmark in the cohort", not (set(names) & DEV), str(sorted(set(names) & DEV))))
    out.append(("n_benchmarks equals row count 4", result.get("n_benchmarks") == len(rows) == 4,
                f"{result.get('n_benchmarks')} field, {len(rows)} rows"))
    for r in rows:
        b = r.get("benchmark")
        src = raw.get(b)
        same = src is not None and json.dumps(src, sort_keys=True) == json.dumps(r, sort_keys=True)
        out.append((f"{b}: row identical to its raw source row", same, "attempt 1 progress" if b in FROM_ATTEMPT1 else "amendment 1 progress"))
        out.append((f"{b}: n_tasks equals distinct tasks in data", r.get("n_tasks") == n_tasks.get(b),
                    f"{r.get('n_tasks')} vs {n_tasks.get(b)}"))
        out.append((f"{b}: n_models equals models with 2 or more scaffolds", r.get("n_models") == n_elig.get(b) == COHORT_COUNTS.get(b),
                    f"{r.get('n_models')} vs data {n_elig.get(b)} vs protocol {COHORT_COUNTS.get(b)}"))
        vc = r.get("vc", {})
        ok_vc = all(k in vc and vc[k] >= 0 for k in ("I", "M", "A", "IM", "IA", "MA"))
        out.append((f"{b}: 6 non-negative variance components", ok_vc, ""))
        p = eq3(vc, r["n_tasks"] / 2) if ok_vc and r.get("n_tasks") else float("nan")
        out.append((f"{b}: Eq. 3 at n_i/2, n_a=1 recomputed", close(p, r.get("eq3_pred_half", float("nan"))),
                    f"{p:.6f} vs {r.get('eq3_pred_half')}"))
        out.append((f"{b}: d = R - P", close(r["r_mean"] - r["eq3_pred_half"], r["d"]), f"{r['d']:.6f}"))
        out.append((f"{b}: r_lo <= R <= r_hi within [-1, 1]", -1 <= r["r_lo"] <= r["r_mean"] <= r["r_hi"] <= 1,
                    f"{r['r_lo']:.3f} {r['r_mean']:.3f} {r['r_hi']:.3f}"))
    if len(rows) == 4:
        p = pooled(rows)
        rep = result.get("pooled", {})
        out.append(("pooled D, interval and half-width recomputed", all(close(p[k], rep.get(k, float("nan"))) for k in p),
                    json.dumps({k: round(v, 6) for k, v in p.items()})))
        out.append(("half-width under the 0.30 floor", p["half_width"] <= 0.30, f"{p['half_width']:.4f}"))
    return out


def corruptions(result):
    tests = []
    c = copy.deepcopy(result)
    c["rows"][0], c["rows"][1] = c["rows"][1], c["rows"][0]
    tests.append(("reorder: swap the first two rows", c))
    c = copy.deepcopy(result)
    c["rows"][3]["r_mean"] += 0.05
    c["rows"][3]["d"] += 0.05
    tests.append(("score change: scicode R and d raised by 0.05", c))
    c = copy.deepcopy(result)
    c["rows"][0]["r_hi"] -= 0.02
    tests.append(("score change: corebench_hard upper bound lowered by 0.02", c))
    c = copy.deepcopy(result)
    c["rows"] = c["rows"][:3]
    c["pooled"] = pooled(c["rows"])
    tests.append(("membership change: drop scicode and repool", c))
    c = copy.deepcopy(result)
    c["rows"][2]["benchmark"] = "scienceagentbench"
    tests.append(("membership change: onlinemind2web replaced by an excluded benchmark", c))
    c = copy.deepcopy(result)
    c["rows"][1]["benchmark"], c["rows"][2]["benchmark"] = "onlinemind2web", "gaia"
    tests.append(("label flip: gaia and onlinemind2web labels swapped", c))
    c = copy.deepcopy(result)
    c["rows"][1]["d"] = -c["rows"][1]["d"]
    tests.append(("label flip: sign of gaia d flipped", c))
    c = copy.deepcopy(result)
    c["rows"][0]["vc"]["MA"] *= 2
    tests.append(("variance component change: corebench_hard MA doubled", c))
    return tests


def main():
    out_path = OUT
    if os.path.exists(out_path):
        raise SystemExit("results/extension-validation.json exists; a validation record is never overwritten")
    with open(os.path.join(PKG, INPUTS[0])) as f:
        result = json.load(f)
    raw = {r["benchmark"]: r for r in jsonl(INPUTS[2]) if r["benchmark"] in FROM_ATTEMPT1}
    raw.update({r["benchmark"]: r for r in jsonl(INPUTS[1]) if r["benchmark"] not in FROM_ATTEMPT1})
    n_tasks, n_elig = data_counts()

    checks = [("data sha256 equals PROTOCOL.md", sha(DATA) == DATA_SHA, DATA_SHA[:12])]
    for b in ("onlinemind2web", "scicode"):
        with open(os.path.join(PKG, f"results/extension-a1/{b}.json")) as f:
            single = json.load(f)
        checks.append((f"{b}: per-benchmark file equals its progress row",
                       json.dumps(single, sort_keys=True) == json.dumps(raw.get(b), sort_keys=True), ""))
    a1_names = [r["benchmark"] for r in jsonl(INPUTS[1])]
    at1_names = [r["benchmark"] for r in jsonl(INPUTS[2])]
    checks.append(("split of rows: attempt 1 holds corebench_hard, gaia; amendment 1 holds onlinemind2web, scicode",
                   sorted(at1_names) == ["corebench_hard", "gaia"] and sorted(a1_names) == ["onlinemind2web", "scicode"],
                   f"{at1_names} / {a1_names}"))
    checks.append(("amendment and source fields named", result.get("amendment") == "AMENDMENT-1.md"
                   and result.get("rows_from_attempt1") == INPUTS[2], ""))
    checks += check(result, raw, n_tasks, n_elig)

    ctests = []
    for name, bad in corruptions(result):
        failed = [n for n, ok, _ in check(bad, raw, n_tasks, n_elig) if not ok]
        # same corruption planted in the raw rows too, so only the recomputations can catch it
        raw_bad = {r["benchmark"]: r for r in bad["rows"]}
        deep = [n for n, ok, _ in check(bad, raw_bad, n_tasks, n_elig) if not ok and "raw source" not in n]
        ctests.append({"name": name, "rejected": bool(failed) and bool(deep),
                       "first_failed_check": failed[0] if failed else "",
                       "failed_with_raw_also_corrupted": deep[0] if deep else ""})

    p = pooled(result["rows"])
    rec = {
        "validator": "validate/validate_extension.py",
        "inputs": {k: sha(os.path.join(PKG, k)) for k in INPUTS} | {DATA: sha(DATA)},
        "passed": all(ok for _, ok, _ in checks) and all(t["rejected"] for t in ctests),
        "checks": [{"name": n, "ok": bool(ok), "detail": d} for n, ok, d in checks],
        "corruption_tests": ctests,
        "recomputed": {"primary_endpoint": p["D"], "D_lo": p["D_lo"], "D_hi": p["D_hi"], "half_width": p["half_width"],
                       "verdict_by_protocol_rules": verdict(p),
                       "per_benchmark_d": {r["benchmark"]: r["d"] for r in result["rows"]},
                       "per_benchmark_P": {r["benchmark"]: eq3(r["vc"], r["n_tasks"] / 2) for r in result["rows"]}},
        "not_checked": "R and its bootstrap interval are not recomputed from the data: that needs the seeded split and "
                       "bootstrap stream, which only the clean rerun (results/rerun.json) re-derives.",
    }
    with open(out_path, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"passed": rec["passed"], "failed_checks": [c["name"] for c in rec["checks"] if not c["ok"]],
                      "corruptions_rejected": sum(t["rejected"] for t in ctests), "of": len(ctests),
                      "D": p["D"], "verdict": rec["recomputed"]["verdict_by_protocol_rules"]}, indent=1))
    return 0 if rec["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
