"""Run the traffic-split check on real data, then compare with the published dates."""
import sys
import duckdb
import pandas as pd
from srm import check_tests, find_broken_period

con = duckdb.connect(sys.argv[1] if len(sys.argv) > 1 else "data/coinflip.duckdb", read_only=True)
t = check_tests(con.execute("SELECT * FROM arms").df())
print(f"checked {len(t)}  failed {t.failed.sum()}  rate {t.failed.mean():.2%}  expected by chance {len(t)*0.001:.1f}")
r = find_broken_period(t)
print("FOUND ", r["start"].date(), "to", r["end"].date(), f"inside {r['rate_inside']:.1%} outside {r['rate_outside']:.1%}")

# Published dates are used only from here on, to score the answer.
a, b = pd.Timestamp("2013-06-25"), pd.Timestamp("2014-01-11")
inside = (t.created_at >= a) & (t.created_at < b)
print("PUBLISHED 2013-06-25 to 2014-01-10")
print(t.groupby(inside).failed.agg(["sum", "count", "mean"]).rename(index={True: "published period", False: "other"}))
print(t.groupby("arms").failed.agg(["sum", "count", "mean"]))
