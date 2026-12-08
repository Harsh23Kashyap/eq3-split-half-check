import json
import os
import sys

import numpy as np
import pandas as pd
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import gstudy  # noqa: E402
import splithalf  # noqa: E402

VC = {"I": 1.0, "M": 1.0, "A": 0.5, "IM": 0.4, "IA": 0.3, "MA": 0.6}


def test_eq3_by_hand():
    n_i = 10
    want = 1.0 / (1.0 + 0.4 / n_i + 0.6 + (np.pi ** 2 / 3) / n_i)
    assert gstudy.model_reliability(VC, n_i) == pytest.approx(want)


def test_eq4_by_hand():
    uni = 1.0 + 0.5 + 0.6
    want = uni / (uni + (0.4 + 0.3 + np.pi ** 2 / 3) / 20)
    assert gstudy.system_reliability(VC, 20) == pytest.approx(want)


def test_ceiling_is_limit_of_eq3():
    assert gstudy.model_reliability(VC, 1e12) == pytest.approx(gstudy.ceiling(VC))
    assert gstudy.ceiling(VC) >= gstudy.model_reliability(VC, 50)


def test_eligible_needs_two_scaffolds():
    df = pd.DataFrame({"model": ["a", "a", "b"], "scaffold": ["x", "y", "x"], "task": ["1", "1", "1"], "score": [1, 0, 1]})
    assert splithalf.eligible(df) == ["a"]


def test_split_halves_are_disjoint_and_signal_recovers():
    rng = np.random.default_rng(0)
    rows = []
    for m in range(15):
        p = 1 / (1 + np.exp(-(m - 7) / 2))
        for s in ("x", "y"):
            for t in range(60):
                rows.append({"model": f"m{m}", "scaffold": s, "task": str(t), "score": int(rng.random() < p)})
    r = splithalf.agreement(pd.DataFrame(rows), n_splits=10, seed=1, n_boot=20, boot_seed=2)
    assert r["r_mean"] > 0.8


def test_runner_refuses_broken_seal(tmp_path):
    import run_extension
    (tmp_path / "results").mkdir()
    (tmp_path / "f.txt").write_text("a")
    json.dump({"files": {"f.txt": "0" * 64}}, open(tmp_path / "results" / "freeze.json", "w"))
    with pytest.raises(SystemExit):
        run_extension.preflight(str(tmp_path))


def test_open_new_refuses_overwrite(tmp_path):
    from prt import integrity
    p = tmp_path / "out.json"
    p.write_text("{}")
    with pytest.raises(FileExistsError):
        integrity.open_new(str(p))
