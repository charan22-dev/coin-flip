"""Traffic-split (sample ratio mismatch) check, and a search for a broken period.

Rules fixed before looking at real data:
- each arm of a test should get an equal share of viewers
- a test fails if the chi-square p-value is below 0.001
- the broken period is the run of weeks whose failure rate differs most
  from all other weeks (binomial likelihood ratio), at least 4 weeks long
"""
import numpy as np
import pandas as pd
from scipy.special import xlogy
from scipy.stats import chisquare

ALPHA = 0.001
MIN_WEEKS = 4


def check_tests(arms, alpha=ALPHA):
    rows = []
    for test_id, g in arms.groupby("test_id"):
        n = g["impressions"].to_numpy(dtype=float)
        if len(n) < 2 or np.isnan(n).any() or (n <= 0).any():
            continue
        p = chisquare(n).pvalue
        rows.append((test_id, g["created_at"].min(), len(n), n.sum(), p, p < alpha))
    return pd.DataFrame(rows, columns=["test_id", "created_at", "arms", "viewers", "p_value", "failed"])


def _loglik(k, n):
    return xlogy(k, k / n) + xlogy(n - k, (n - k) / n)


def find_broken_period(tests, min_weeks=MIN_WEEKS):
    week = tests["created_at"].dt.to_period("W-SUN").dt.start_time
    w = tests.groupby(week)["failed"].agg(["sum", "count"]).sort_index()
    k, n = w["sum"].to_numpy(float), w["count"].to_numpy(float)
    K, N = k.sum(), n.sum()
    best = None
    for i in range(len(w)):
        for j in range(i + min_weeks, len(w) + 1):
            ki, ni = k[i:j].sum(), n[i:j].sum()
            ko, no = K - ki, N - ni
            if no == 0 or ki / ni <= ko / no:
                continue
            score = _loglik(ki, ni) + _loglik(ko, no) - _loglik(K, N)
            if best is None or score > best["score"]:
                best = dict(score=score, start=w.index[i], end=w.index[j - 1] + pd.Timedelta(days=6),
                            rate_inside=ki / ni, rate_outside=ko / no)
    return best
