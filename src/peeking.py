"""Daily checking on ASOS experiments. Rules: docs/day3-rules.md"""
import numpy as np
import pandas as pd
from scipy.stats import chisquare, norm

Z = norm.ppf(0.975)
PHI = 8.0
RACE = ["experiment_id", "variant_id", "metric_id"]


def load(path="data/raw/asos.csv"):
    d = pd.read_csv(path).dropna(subset=["variance_c", "variance_t"])
    d = d[(d.variance_c > 0) & (d.variance_t > 0)].copy()
    d["day"] = np.ceil(d.time_since_start).astype(int)
    d = d.sort_values(RACE + ["time_since_start"]).groupby(RACE + ["day"], as_index=False).last()
    d["diff"] = d.mean_t - d.mean_c
    d["z"] = d["diff"] / np.sqrt(d.variance_c / d.count_c + d.variance_t / d.count_t)
    d["info"] = d.count_c * d.count_t / (d.count_c + d.count_t)
    return d


def safe_limit(info, phi=PHI, alpha=0.05):
    """|z| needed at each look so that daily checking stays honest. Last value of info is the planned end."""
    r = phi * np.asarray(info, float) / np.asarray(info, float)[-1]
    return np.sqrt((1 + r) / r * (np.log(1 + r) - 2 * np.log(alpha)))


def first_true(x):
    x = np.asarray(x)
    return int(np.argmax(x)) if x.any() else None


def replay(d):
    rows = []
    for key, g in d.groupby(RACE):
        z, diff = g.z.to_numpy(), g["diff"].to_numpy()
        info = np.maximum.accumulate(g["info"].to_numpy())
        n = g[["count_c", "count_t"]].to_numpy()[-1]
        win, any_, safe = first_true(z > Z), first_true(abs(z) > Z), first_true(z > safe_limit(info))
        last = len(z) - 1
        rows.append(dict(zip(RACE, key)) | dict(
            looks=len(z), final_z=z[-1], uneven=chisquare(n).pvalue < 0.001,
            early=win is not None and win < last,
            vanished=win is not None and win < last and z[-1] <= Z,
            kept=diff[-1] / diff[win] if win is not None else np.nan,
            stop_share=(win + 1) / len(z) if win is not None else np.nan,
            early_any=any_ is not None and any_ < last,
            vanished_any=any_ is not None and any_ < last and not (abs(z[-1]) > Z and z[-1] * z[any_] > 0),
            safe_early=safe is not None and safe < last,
            safe_vanished=safe is not None and safe < last and z[-1] <= Z,
            safe_kept=diff[-1] / diff[safe] if safe is not None else np.nan))
    return pd.DataFrame(rows)


def luck(d, rng, runs=2000):
    """No true difference: share of races where each rule claims one."""
    out = []
    for _, g in d.groupby(RACE):
        info = np.maximum.accumulate(g["info"].to_numpy())
        step = np.sqrt(np.diff(info, prepend=0))
        z = np.cumsum(rng.standard_normal((runs, len(info))) * step, axis=1) / np.sqrt(info)
        out.append(((abs(z[:, -1]) > Z).mean(), (abs(z) > Z).any(1).mean(), (abs(z) > safe_limit(info)).any(1).mean()))
    return np.mean(out, axis=0)


def interval(r, hit, base, rng, runs=5000):
    """95% interval for hit / base, resampling whole experiments."""
    s = r.groupby("experiment_id")[[hit, base]].sum().to_numpy(float)
    pick = s[rng.integers(0, len(s), (runs, len(s)))].sum(1)
    return np.nanpercentile(pick[:, 0] / pick[:, 1], [2.5, 97.5])
