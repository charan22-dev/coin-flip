"""Real winners vs lucky ones. Rules: docs/day2-rules.md"""
import numpy as np
import pandas as pd
from scipy.stats import norm

ALPHA = 0.05


def pair_p(c1, n1, c2, n2):
    """Two-sided two-proportion z-test."""
    pool = (c1 + c2) / (n1 + n2)
    se = np.sqrt(pool * (1 - pool) * (1 / n1 + 1 / n2))
    if se == 0:
        return 1.0
    return float(2 * norm.sf(abs(c1 / n1 - c2 / n2) / se))


def judge(clicks, viewers):
    c, n = np.asarray(clicks, float), np.asarray(viewers, float)
    top = int(np.argmax(c / n))
    ps = [pair_p(c[top], n[top], c[i], n[i]) for i in range(len(c)) if i != top]
    return top, min(ps), max(ps)


def lift(clicks, viewers, top):
    c, n = np.asarray(clicks, float), np.asarray(viewers, float)
    rest = (c.sum() - c[top]) / (n.sum() - n[top])
    return (c[top] / n[top]) / rest - 1 if rest > 0 else np.nan


def bh(p, q=ALPHA):
    """Benjamini-Hochberg: which p-values pass at false discovery rate q."""
    p = np.asarray(p, float)
    order = np.argsort(p)
    ok = p[order] <= q * np.arange(1, len(p) + 1) / len(p)
    out = np.zeros(len(p), bool)
    if ok.any():
        out[order[: np.nonzero(ok)[0].max() + 1]] = True
    return out


def judge_all(tests):
    """tests: list of (clicks, viewers) arrays."""
    d = pd.DataFrame([judge(c, n) for c, n in tests], columns=["top", "p_any", "p_all"])
    d["hurried"] = d.p_any < ALPHA
    d["real"] = bh(d.p_all)
    return d


def shuffle(tests, rng):
    """Same viewers and total clicks, but clicks land at random: no version is better."""
    return [(rng.multivariate_hypergeometric(n, int(c.sum())), n) for c, n in tests]


def split(tests, rng):
    """Put each viewer at random into half A or half B."""
    a, b = [], []
    for c, n in tests:
        na = n // 2
        ca = rng.hypergeometric(c, n - c, na)
        a.append((ca, na))
        b.append((c - ca, n - na))
    return a, b
