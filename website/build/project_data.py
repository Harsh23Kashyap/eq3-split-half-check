"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import math
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


EXT = "results/extension-a1/extension.json"
RESIDUAL = math.pi ** 2 / 3


def fmt(x):
    return f"{x:.3f}"


def ma_share(vc, n_i):
    """Share of the MA term in the Eq. 3 error at n_i tasks and one scaffold."""
    err = vc["IM"] / n_i + vc["MA"] + RESIDUAL / n_i
    return vc["MA"] / err


def project_results():
    ext = json.load(open(os.path.join(PKG, EXT)))
    backed = {v for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"] for v in c["display_values"]}
    rows = []
    for r in ext["rows"]:
        row = {"benchmark": r["benchmark"], "n_models": r["n_models"], "n_tasks": r["n_tasks"],
               "P": fmt(r["eq3_pred_half"]), "R": fmt(r["r_mean"]), "R_lo": fmt(r["r_lo"]), "R_hi": fmt(r["r_hi"]),
               "d": fmt(r["d"]), "ma_share": fmt(ma_share(r["vc"], r["n_tasks"] / 2))}
        for k, v in row.items():
            if k != "benchmark":
                assert str(v) in backed, f"{r['benchmark']} {k}={v} is not a claims.json display value"
        rows.append(row)
    pooled = {k: fmt(ext["pooled"][k]) for k in ("D", "D_lo", "D_hi", "half_width")}
    for k, v in pooled.items():
        assert v in backed, f"pooled {k}={v} is not a claims.json display value"
    return {"source": EXT, "rows": rows, "pooled": pooled}


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data.update(project_results())
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
