"""Day 3: what happens when a team stops at the first good result. Rules: docs/day3-rules.md"""
import sys
import numpy as np
from peeking import Z, interval, load, luck, replay

d = load(*sys.argv[1:])
r = replay(d)
rng = np.random.default_rng(2026)
print(f"races {len(r)}  experiments {r.experiment_id.nunique()}  median daily looks {r.looks.median():.0f}")
paper = {1: 26, 2: 27, 3: 25, 4: 27}  # Liu et al. (2021), Table 2: t-test significant at the end
for m, g in r.groupby("metric_id"):
    print(f"CHECK measure {m}, significant at the end: {(abs(g.final_z) > Z).sum()} of {len(g)}  (paper: {paper[m]})")


def show(name, x):
    lo, hi = interval(x, "vanished", "early", rng)
    e = x[x.early]
    print(f"{name}: early wins {len(e)} of {len(x)}, vanished {e.vanished.sum()} = {e.vanished.mean():.0%} "
          f"(95% {lo:.0%} to {hi:.0%}); median kept {e.kept.median():.0%}, median stop at {e.stop_share.median():.0%} of the test")


print()
show("MAIN", r)
show("Only even splits", r[~r.uneven])
for m in (1, 2, 3, 4):
    show(f"  measure {m}", r[r.metric_id == m])
a = r[r.early_any]
print(f"Either direction: {len(a)} early calls, vanished {a.vanished_any.sum()} = {a.vanished_any.mean():.0%}")
s = r[r.safe_early]
print(f"Safer rule: {len(s)} early wins, vanished {s.safe_vanished.sum()} = {s.safe_vanished.mean():.0%}; median kept {s.safe_kept.median():.0%}")
print(f"Wins at the end if nobody peeks: {(r.final_z > Z).sum()} of {len(r)}")
one, daily, safe = luck(d, rng)
print(f"\nLUCK ONLY  one look {one:.1%}  daily looks {daily:.1%}  safer rule {safe:.1%}")
