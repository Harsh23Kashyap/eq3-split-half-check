"""Run the sealed extension once inside a receipt, then write results/extension-run.json.

The sealed runner writes a short extension-run.json of its own; that first version is copied unchanged to
results/extension/extension-run.runner.json before the full record replaces it.
"""
import json
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, "../../toolkit")
from prt import integrity  # noqa: E402

PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
CMD = [PY, os.path.join(PKG, "scripts", "run_extension.py")]
RUN_DIR = os.path.join(PKG, "results", "extension")
RECEIPT = os.path.join(RUN_DIR, "receipts", "run_extension.json.gz")
RECORD = os.path.join(PKG, "results", "extension-run.json")
DATA = "../../cache/repos/scaffold_eval/data/hal_response_matrix.csv"


def stamp():
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")


def main():
    if os.path.exists(RECEIPT):
        raise SystemExit("receipt already exists; a new attempt needs an AMENDMENT and a new run directory")
    started = stamp()
    inputs = [p for p in (DATA,) if os.path.exists(p)]
    rec = integrity.run_with_receipt(CMD, RECEIPT, cwd=PKG, timeout=3600, inputs=inputs)
    finished = stamp()
    runner_copy = None
    if os.path.exists(RECORD):
        runner_copy = os.path.join(RUN_DIR, "extension-run.runner.json")
        shutil.copyfile(RECORD, runner_copy)
    outputs = [os.path.relpath(p, PKG) for p in (os.path.join(RUN_DIR, "extension.json"),
                                                 os.path.join(RUN_DIR, "progress.jsonl"),
                                                 RECEIPT) if os.path.exists(p)]
    record = {"ran": True, "command": " ".join(CMD), "started": started, "finished": finished,
              "exit_code": rec["returncode"], "timed_out": rec["timed_out"], "outputs": outputs,
              "receipts": 1}
    if runner_copy:
        record["runner_record"] = os.path.relpath(runner_copy, PKG)
    if rec["returncode"] != 0:
        record["failure_kept"] = os.path.relpath(RECEIPT, PKG)
    with open(RECORD, "w") as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    print(json.dumps(record, indent=1))
    sys.stderr.write(rec["stderr"][-3000:])


if __name__ == "__main__":
    main()
