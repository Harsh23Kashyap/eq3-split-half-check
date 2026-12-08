"""Empirical cross-scaffold split-half agreement of model scores, the out-of-sample check on Eq. 3."""
import numpy as np


def eligible(sub):
    """Models observed under at least 2 scaffolds."""
    per = sub.groupby("model")["scaffold"].nunique()
    return sorted(per[per >= 2].index)


def _logit_score(cells):
    s, n = cells
    return np.log((s + 0.5) / (n - s + 0.5))


def one_split(sub, models, rng):
    tasks = np.array(sorted(sub["task"].unique()))
    rng.shuffle(tasks)
    half = len(tasks) // 2
    h1, h2 = set(tasks[:half]), set(tasks[half:2 * half])
    a, b = [], []
    for m in models:
        ms = sub[sub["model"] == m]
        scafs = sorted(ms["scaffold"].unique())
        s1, s2 = rng.choice(scafs, size=2, replace=False)
        x = ms[(ms["scaffold"] == s1) & ms["task"].isin(h1)]["score"]
        y = ms[(ms["scaffold"] == s2) & ms["task"].isin(h2)]["score"]
        if len(x) == 0 or len(y) == 0:
            continue
        a.append(_logit_score((x.sum(), len(x))))
        b.append(_logit_score((y.sum(), len(y))))
    if len(a) < 4 or np.std(a) == 0 or np.std(b) == 0:
        return np.nan, len(a)
    return float(np.corrcoef(a, b)[0, 1]), len(a)


def agreement(sub, n_splits, seed, n_boot, boot_seed):
    """Mean split-half r over n_splits, and a 95% interval from resampling models with replacement."""
    models = eligible(sub)
    rng = np.random.default_rng(seed)
    rs = [one_split(sub, models, rng)[0] for _ in range(n_splits)]
    r_mean = float(np.nanmean(rs))
    brng = np.random.default_rng(boot_seed)
    boots = []
    for _ in range(n_boot):
        pick = list(brng.choice(models, size=len(models), replace=True))
        parts = [sub[sub["model"] == m].assign(model=f"{m}#{k}") for k, m in enumerate(pick)]
        bsub = parts[0]._append(parts[1:]) if len(parts) > 1 else parts[0]
        r, _ = one_split(bsub, sorted(bsub["model"].unique()), np.random.default_rng(int(brng.integers(1 << 31))))
        boots.append(r)
    lo, hi = np.nanpercentile(boots, [2.5, 97.5])
    return {"n_models": len(models), "r_mean": r_mean, "r_lo": float(lo), "r_hi": float(hi)}
