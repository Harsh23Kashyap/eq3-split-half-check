"""AMENDMENT-1 driver: one receipt per remaining benchmark, then the pooled endpoint over all 4 rows."""
import json
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import run_extension as rx  # noqa: E402

PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
RUN_DIR = os.path.join(PKG, "results", "extension-a1")
ATTEMPT1 = os.path.join(PKG, "results", "extension", "progress.jsonl")
RECORD = os.path.join(PKG, "results", "extension-run.json")
DATA = "../../cache/repos/scaffold_eval/data/hal_response_matrix.csv"
REMAINING = ("onlinemind2web", "scicode")


def stamp():
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")


def rel(p):
    return os.path.relpath(p, PKG)


def main():
    rx.preflight()
    started = stamp()
    receipts, failed = [], []
    for b in REMAINING:
        path = os.path.join(RUN_DIR, "receipts", f"{b}.json.gz")
        cmd = [PY, os.path.join(HERE, "amendment1_one.py"), b]
        rec = rx.integrity.run_with_receipt(cmd, path, cwd=PKG, timeout=6 * 3600, inputs=[DATA])
        receipts.append(path)
        if rec["returncode"] != 0:
            failed.append(b)
            sys.stderr.write(rec["stderr"][-3000:])
    rows = [json.loads(line) for line in open(ATTEMPT1) if line.strip()]
    rows += [json.load(open(os.path.join(RUN_DIR, f"{b}.json"))) for b in REMAINING if b not in failed]
    order = {b: i for i, b in enumerate(rx.COHORT)}
    rows.sort(key=lambda r: order[r["benchmark"]])
    result = {"amendment": "AMENDMENT-1.md", "rows_from_attempt1": rel(ATTEMPT1), "rows": rows,
              "pooled": rx.pooled(rows) if len(rows) >= 3 else None, "n_benchmarks": len(rows)}
    out = os.path.join(RUN_DIR, "extension.json")
    with rx.integrity.open_new(out) as f:
        json.dump(result, f, indent=1)
    finished = stamp()
    shutil.copyfile(RECORD, os.path.join(PKG, "results", "extension", "extension-run.attempt1.json"))
    outputs = [rel(out), rel(os.path.join(RUN_DIR, "progress.jsonl")), rel(ATTEMPT1)] + [rel(p) for p in receipts]
    record = {"ran": True, "command": f"{PY} {os.path.join(HERE, 'amendment1_drive.py')}", "started": started,
              "finished": finished, "exit_code": 1 if failed else 0, "outputs": [o for o in outputs if os.path.exists(os.path.join(PKG, o))],
              "receipts": len(receipts) + 1, "amendment": "AMENDMENT-1.md",
              "attempt1": {"record": "results/extension/extension-run.attempt1.json", "timed_out": True,
                           "receipt": "results/extension/receipts/run_extension.json.gz"}}
    if failed:
        record["failure_kept"] = [rel(os.path.join(RUN_DIR, "receipts", f"{b}.json.gz")) for b in failed]
    with open(RECORD, "w") as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    print(json.dumps(result["pooled"], indent=1))


if __name__ == "__main__":
    main()
