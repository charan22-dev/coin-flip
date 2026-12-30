"""Day 2 follow-up, written AFTER seeing the main result. Why: docs/day2-rules.md, "What we got wrong"."""
import sys
import numpy as np
import pandas as pd
from scipy.stats import chi2, norm
from srm import check_tests
from winners import bh, judge_all, lift, split

d = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else "data/raw/upworthy_exploratory.csv", index_col=0)
d = d.rename(columns={"clickability_test_id": "test_id"})
d["created_at"] = pd.to_datetime(d.created_at, format="ISO8601")
t = check_tests(d)
in_period = (t.created_at >= "2013-06-25") & (t.created_at < "2014-01-11")
d = d[d.test_id.isin(t[~in_period & ~t.failed].test_id)].sort_values(["test_id", "slug"])
as_list = lambda x: [(g.clicks.to_numpy(np.int64), g.impressions.to_numpy(np.int64)) for _, g in x.groupby("test_id")]


def any_difference(tests):
    """Chi-square per test: do the versions differ at all?"""
    p = []
    for c, n in tests:
        r = c.sum() / n.sum()
        p.append(chi2.sf((((c - n * r) ** 2) / (n * r)).sum() / (1 - r), len(c) - 1) if 0 < r < 1 else 1.0)
    return np.array(p)


seen = ["test_id", "headline", "eyecatcher_id", "excerpt"]
merged = d.groupby(seen, dropna=False, as_index=False)[["clicks", "impressions"]].sum()
size = merged.groupby("test_id").size()
sets = {"excerpt counted as visible": as_list(merged[merged.test_id.isin(size[size > 1].index)]),
        "nothing merged": as_list(d)}
for name, tests in sets.items():
    j = judge_all(tests)
    print(f"{name}: tests {len(tests)}  hurried {j.hurried.mean():.1%}  real {j.real.sum()} ({j.real.mean():.1%})  "
          f"any real difference {bh(any_difference(tests)).mean():.1%}")

tests = sets["excerpt counted as visible"]
rng = np.random.default_rng(2027)
rows = []
for _ in range(50):
    a, b = split(tests, rng)
    j, diff = judge_all(a), bh(any_difference(a))
    lb = np.array([lift(c, n, k) for (c, n), k in zip(b, j.top)])
    la = np.array([lift(c, n, k) for (c, n), k in zip(a, j.top)])
    for rule, m in (("hurried", j.hurried.to_numpy()), ("any difference", diff), ("real", j.real.to_numpy())):
        m = m & np.isfinite(la) & np.isfinite(lb)
        rows.append((rule, m.sum(), np.median(la[m]), np.median(lb[m]), (lb[m] <= 0).mean()))
print(pd.DataFrame(rows, columns=["rule", "wins", "lift_A", "lift_B", "no_better_in_B"]).groupby("rule").mean().round(3))

n, rate = merged.impressions.median(), merged.clicks.sum() / merged.impressions.sum()
z = norm.ppf(0.975) + norm.ppf(0.8)
mde = z * np.sqrt(2 * rate * (1 - rate) / n) / rate
print(f"typical version: {n:.0f} viewers, click rate {rate:.2%}; smallest lift found 8 times in 10: {mde:.0%}")
print(f"viewers per version to find a 20% lift: {2 * rate * (1 - rate) * (z / (0.2 * rate)) ** 2:,.0f}")
