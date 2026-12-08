"""Check a downloaded split-half check record against the site's saved data. Exit 0 only if every field agrees."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CANDIDATES = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]


def main(path):
    record = json.load(open(path))
    data_path = next(p for p in CANDIDATES if os.path.exists(p))
    data = json.load(open(data_path))
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    problems = []
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("saved data does not match its own hash")
    for key in ("schema", "package_version", "data_sha256", "source", "pooled"):
        want = data["data_sha256"] if key == "data_sha256" else data.get(key)
        if record.get(key) != want:
            problems.append(f"{key} differs from the saved data")
    ids = {c["id"] for c in data["claims"]}
    if not record.get("claim_ids") or not set(record["claim_ids"]) <= ids:
        problems.append("claim ids missing or not in the saved data")
    rows = {r["benchmark"]: r for r in data["rows"]}
    for side in ("selected", "compared"):
        row = record.get(side) or {}
        if rows.get(row.get("benchmark")) != row:
            problems.append(f"{side} row differs from the saved data")
        elif abs(float(row["R"]) - float(row["P"]) - float(row["d"])) > 0.0015:
            problems.append(f"{side}: d is not R - P")
    if record.get("selected", {}).get("benchmark") == record.get("compared", {}).get("benchmark"):
        problems.append("selected and compared are the same benchmark")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
