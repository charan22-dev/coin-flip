"""Day 2: count real and lucky winners. Rules: docs/day2-rules.md"""
import sys
import duckdb
import numpy as np
import pandas as pd
from srm import check_tests
from winners import judge_all, lift, shuffle, split

con = duckdb.connect(sys.argv[1] if len(sys.argv) > 1 else "data/coinflip.duckdb", read_only=True)
arms = con.execute("SELECT * FROM arms ORDER BY test_id, headline, eyecatcher_id").df()
t = check_tests(arms)
in_period = (t.created_at >= "2013-06-25") & (t.created_at < "2014-01-11")
keep = set(t[~in_period & ~t.failed].test_id)
arms = arms[arms.test_id.isin(keep)]

merged = arms.groupby(["test_id", "headline", "eyecatcher_id"], dropna=False, as_index=False)[["clicks", "impressions"]].sum()
sizes = merged.groupby("test_id").size()
as_list = lambda d: [(g.clicks.to_numpy(np.int64), g.impressions.to_numpy(np.int64)) for _, g in d.groupby("test_id")]
real_tests = as_list(merged[merged.test_id.isin(sizes[sizes > 1].index)])
same_tests = as_list(arms[arms.test_id.isin(sizes[sizes == 1].index)])
print(f"kept {len(keep)}  different versions {len(real_tests)}  same-vs-same {len(same_tests)}")

r = judge_all(real_tests)
r["lift"] = [lift(c, n, k) for (c, n), k in zip(real_tests, r.top)]
print(f"\nMAIN  hurried {r.hurried.sum()} ({r.hurried.mean():.1%})  real {r.real.sum()} ({r.real.mean():.1%})")
print(f"real as share of hurried {(r.real & r.hurried).sum() / r.hurried.sum():.1%}")
print("median lift  hurried", f"{r[r.hurried].lift.median():.1%}", " real", f"{r[r.real].lift.median():.1%}")

s = judge_all(same_tests)
print(f"\nCHECK 1 same-vs-same  hurried {s.hurried.sum()} ({s.hurried.mean():.1%})  real {s.real.sum()} ({s.real.mean():.1%})")

rng = np.random.default_rng(2026)
f = pd.DataFrame([judge_all(shuffle(real_tests, rng))[["hurried", "real"]].sum() for _ in range(200)])
print(f"\nCHECK 2 shuffle  hurried false wins {f.hurried.mean():.0f} ({f.hurried.mean() / len(real_tests):.1%})  "
      f"real-rule false wins {f.real.mean():.2f} per run")

out = []
for _ in range(50):
    a, b = split(real_tests, rng)
    j = judge_all(a)
    la = np.array([lift(c, n, k) for (c, n), k in zip(a, j.top)])
    lb = np.array([lift(c, n, k) for (c, n), k in zip(b, j.top)])
    for rule in ("hurried", "real"):
        m = j[rule].to_numpy() & np.isfinite(la) & np.isfinite(lb)
        out.append((rule, m.sum(), np.median(la[m]), np.median(lb[m]), la[m].mean(), lb[m].mean(), (lb[m] <= 0).mean()))
print("\nCHECK 3 split halves (average of 50 splits)")
print(pd.DataFrame(out, columns=["rule", "wins", "median_lift_A", "median_lift_B", "mean_lift_A", "mean_lift_B", "no_better_in_B"])
      .groupby("rule").mean().round(3).to_string())
r.to_csv("data/day2_tests.csv", index=False)
