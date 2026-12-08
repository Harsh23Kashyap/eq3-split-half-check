"""Per-benchmark crossed random-effects logit fit (paper Eq. 2) and G-coefficients (Eqs. 3, 4, 8).

Estimator: statsmodels BinomialBayesMixedGLM.fit_vb (mean-field variational Bayes), a fast
substitute for the paper's brms/NUTS fits. Variances are exp(2 * posterior mean of log SD).
"""
import numpy as np
import pandas as pd
import scipy.sparse as sp
from statsmodels.genmod.bayes_mixed_glm import BinomialBayesMixedGLM

DATA = "../../cache/repos/scaffold_eval/data/hal_response_matrix.csv"
RESIDUAL = np.pi ** 2 / 3
COMPONENTS = ("I", "M", "A", "IM", "IA", "MA")


def load(path=DATA):
    df = pd.read_csv(path)
    df["task"] = df["task_id"].astype(str)
    df["model"] = df["model_name"].astype(str)
    df["scaffold"] = df["agent_name"].astype(str)
    return df


def _codes(series):
    return pd.factorize(series)[0]


def design_matrix(df):
    keys = {
        "I": df["task"],
        "M": df["model"],
        "A": df["scaffold"],
        "IM": df["task"] + "|" + df["model"],
        "IA": df["task"] + "|" + df["scaffold"],
        "MA": df["model"] + "|" + df["scaffold"],
    }
    blocks, ident = [], []
    n = len(df)
    for k, comp in enumerate(COMPONENTS):
        codes = _codes(keys[comp])
        m = codes.max() + 1
        blocks.append(sp.csr_matrix((np.ones(n), (np.arange(n), codes)), shape=(n, m)))
        ident.append(np.full(m, k))
    return sp.hstack(blocks).tocsr(), np.concatenate(ident)


def fit_benchmark(df):
    exog_vc, ident = design_matrix(df)
    model = BinomialBayesMixedGLM(df["score"].to_numpy(float), np.ones((len(df), 1)), exog_vc, ident,
                                  vcp_p=1.0, fe_p=2.0)
    res = model.fit_vb()
    return dict(zip(COMPONENTS, np.exp(2 * np.asarray(res.vcp_mean)).tolist()))


def model_reliability(vc, n_i, n_a=1):
    """Eq. 3; the IMA,e term is the fixed logistic residual."""
    err = vc["IM"] / n_i + vc["MA"] / n_a + RESIDUAL / (n_i * n_a)
    return vc["M"] / (vc["M"] + err)


def system_reliability(vc, n_i):
    """Eq. 4."""
    uni = vc["M"] + vc["A"] + vc["MA"]
    return uni / (uni + (vc["IM"] + vc["IA"] + RESIDUAL) / n_i)


def ceiling(vc, n_a=1):
    """Eq. 8, the n_i -> infinity limit of Eq. 3."""
    return vc["M"] / (vc["M"] + vc["MA"] / n_a)
